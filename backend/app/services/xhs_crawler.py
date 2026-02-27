"""小红书爬虫服务"""
import re
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse, parse_qs

import httpx
from loguru import logger

from app.core.config import get_settings
from app.services.browser import BrowserService


class XHSCrawler:
    """小红书数据采集服务"""

    def __init__(self):
        self.settings = get_settings()
        self.browser = BrowserService()
        self._api_client: Optional[httpx.AsyncClient] = None

    @property
    def client(self) -> httpx.AsyncClient:
        """获取 HTTP 客户端"""
        if self._api_client is None:
            self._api_client = httpx.AsyncClient(
                timeout=30,
                headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                    "Accept": "application/json",
                    "Origin": self.settings.xhs_base_url,
                    "Referer": f"{self.settings.xhs_base_url}/",
                },
            )
        return self._api_client

    def _extract_note_id(self, url_or_id: str) -> str:
        """从 URL 或 ID 中提取笔记 ID"""
        # 如果是纯 ID
        if re.match(r"^[a-f0-9]{24}$", url_or_id):
            return url_or_id

        # 从 URL 中提取
        # https://www.xiaohongshu.com/explore/xxxxx
        # https://www.xiaohongshu.com/discovery/item/xxxxx
        # https://xhslink.com/xxxxx
        patterns = [
            r"/explore/([a-f0-9]{24})",
            r"/discovery/item/([a-f0-9]{24})",
            r"/notes/([a-f0-9]{24})",
        ]

        for pattern in patterns:
            match = re.search(pattern, url_or_id)
            if match:
                return match.group(1)

        raise ValueError(f"无法从 {url_or_id} 中提取笔记 ID")

    def _extract_user_id(self, url_or_id: str) -> str:
        """从 URL 或 ID 中提取用户 ID"""
        # 如果是纯 ID
        if re.match(r"^[a-f0-9]{24}$", url_or_id):
            return url_or_id

        # 从 URL 中提取
        # https://www.xiaohongshu.com/user/profile/xxxxx
        patterns = [
            r"/user/profile/([a-f0-9]{24})",
        ]

        for pattern in patterns:
            match = re.search(pattern, url_or_id)
            if match:
                return match.group(1)

        raise ValueError(f"无法从 {url_or_id} 中提取用户 ID")

    async def get_note_detail(self, url_or_id: str) -> dict:
        """获取笔记详情"""
        note_id = self._extract_note_id(url_or_id)

        # 使用 Playwright 获取页面数据
        page = await self.browser.get_page()

        try:
            url = f"{self.settings.xhs_base_url}/explore/{note_id}"
            await page.goto(url)
            await page.wait_for_load_state("networkidle")

            # 等待内容加载
            await page.wait_for_selector(".note-container, .note-content", timeout=10000)

            # 执行 JS 获取数据
            note_data = await page.evaluate("""
                () => {
                    // 尝试从 __INITIAL_STATE__ 获取数据
                    if (window.__INITIAL_STATE__) {
                        return window.__INITIAL_STATE__.note || window.__INITIAL_STATE__;
                    }
                    return null;
                }
            """)

            if note_data:
                return self._parse_note_data(note_data)

            # 如果 JS 获取失败，从页面元素解析
            return await self._parse_note_from_page(page)

        except Exception as e:
            logger.error(f"获取笔记详情失败: {e}")
            raise
        finally:
            await page.close()

    def _parse_note_data(self, data: dict) -> dict:
        """解析笔记数据"""
        note = data.get("note", data)

        # 提取用户信息
        user = note.get("user", {})
        user_info = {
            "user_id": user.get("userId", ""),
            "nickname": user.get("nickname", ""),
            "avatar": user.get("image", ""),
            "red_id": user.get("redId", ""),
            "desc": user.get("desc", ""),
        }

        # 提取图片
        images = []
        for img in note.get("imageList", []):
            images.append({
                "url": img.get("urlDefault", img.get("url", "")),
                "width": img.get("width"),
                "height": img.get("height"),
                "file_id": img.get("fileId"),
            })

        # 提取视频
        video = None
        if note.get("type") == "video":
            video_info = note.get("video", {})
            video = {
                "url": video_info.get("media", {}).get("stream", {}).get("h264", [{}])[0].get("masterUrl", ""),
                "cover": video_info.get("image", ""),
                "duration": video_info.get("duration"),
            }

        # 提取互动数据
        interact_info = note.get("interactInfo", {})

        return {
            "note_id": note.get("noteId", ""),
            "title": note.get("title", ""),
            "desc": note.get("desc", ""),
            "note_type": "video" if note.get("type") == "video" else "normal",
            "user": user_info,
            "images": images,
            "video": video,
            "liked_count": interact_info.get("likedCount", 0),
            "collected_count": interact_info.get("collectedCount", 0),
            "comment_count": interact_info.get("commentCount", 0),
            "share_count": interact_info.get("shareCount", 0),
            "tags": [t.get("name", "") for t in note.get("tagList", [])],
            "ip_location": note.get("ipLocation", ""),
        }

    async def _parse_note_from_page(self, page) -> dict:
        """从页面元素解析笔记数据"""
        # 基础信息
        title = await page.locator(".title, #detail-title").first.text_content() or ""
        desc = await page.locator(".desc, #detail-desc").first.text_content() or ""

        # 用户信息
        user_el = page.locator(".author-wrapper .username, .user-nickname").first
        nickname = await user_el.text_content() or ""

        # 互动数据
        like_count = await page.locator('[data-v-\w+].like-wrapper, .like-count').first.text_content() or "0"
        collect_count = await page.locator('[data-v-\w+].collect-wrapper, .collect-count').first.text_content() or "0"

        return {
            "title": title.strip(),
            "desc": desc.strip(),
            "user": {"nickname": nickname.strip()},
            "liked_count": self._parse_count(like_count),
            "collected_count": self._parse_count(collect_count),
        }

    def _parse_count(self, text: str) -> int:
        """解析数字，如 '1.2万' -> 12000"""
        text = text.strip().replace("+", "")
        if not text:
            return 0

        try:
            if "万" in text:
                return int(float(text.replace("万", "")) * 10000)
            elif "w" in text.lower():
                return int(float(text.lower().replace("w", "")) * 10000)
            return int(text)
        except ValueError:
            return 0

    async def search_notes(
        self,
        keyword: str,
        page: int = 1,
        page_size: int = 20,
        sort_type: str = "general",
    ) -> dict:
        """搜索笔记"""
        search_page = await self.browser.get_page()

        try:
            url = f"{self.settings.xhs_base_url}/search_result?keyword={keyword}&type=note"
            await search_page.goto(url)
            await search_page.wait_for_load_state("networkidle")
            await search_page.wait_for_selector(".note-item, .search-result", timeout=10000)

            # 滚动加载更多
            for _ in range(page - 1):
                await search_page.evaluate("window.scrollBy(0, window.innerHeight)")
                await search_page.wait_for_timeout(1000)

            # 获取笔记列表
            items = await search_page.evaluate("""
                () => {
                    const items = [];
                    document.querySelectorAll('.note-item, .search-result-item').forEach(el => {
                        const link = el.querySelector('a[href*="/explore/"]');
                        const title = el.querySelector('.title, .note-title');
                        const cover = el.querySelector('img');
                        const author = el.querySelector('.author, .user-name');
                        const likes = el.querySelector('.like, .count');

                        if (link) {
                            items.push({
                                note_id: link.href.match(/[a-f0-9]{24}/)?.[0] || '',
                                title: title?.textContent?.trim() || '',
                                cover: cover?.src || '',
                                author: author?.textContent?.trim() || '',
                                likes: likes?.textContent?.trim() || '0',
                            });
                        }
                    });
                    return items;
                }
            """)

            return {
                "keyword": keyword,
                "page": page,
                "page_size": page_size,
                "items": items[:page_size],
                "has_more": len(items) >= page_size,
            }

        except Exception as e:
            logger.error(f"搜索笔记失败: {e}")
            raise
        finally:
            await search_page.close()

    async def get_user_notes(
        self,
        user_id: str,
        page: int = 1,
        page_size: int = 20,
    ) -> dict:
        """获取用户笔记列表"""
        uid = self._extract_user_id(user_id)
        user_page = await self.browser.get_page()

        try:
            url = f"{self.settings.xhs_base_url}/user/profile/{uid}"
            await user_page.goto(url)
            await user_page.wait_for_load_state("networkidle")
            await user_page.wait_for_selector(".note-item, .feeds-item", timeout=10000)

            # 获取用户信息
            user_info = await user_page.evaluate("""
                () => {
                    const nickname = document.querySelector('.user-name, .nickname');
                    const avatar = document.querySelector('.user-avatar img, .avatar img');
                    const desc = document.querySelector('.user-desc, .desc');
                    const redId = document.querySelector('.red-id, .user-redId');

                    return {
                        nickname: nickname?.textContent?.trim() || '',
                        avatar: avatar?.src || '',
                        desc: desc?.textContent?.trim() || '',
                        red_id: redId?.textContent?.replace('小红书号：', '').trim() || '',
                    };
                }
            """)

            # 获取笔记列表
            notes = await user_page.evaluate("""
                () => {
                    const items = [];
                    document.querySelectorAll('.note-item, .feeds-item').forEach(el => {
                        const link = el.querySelector('a[href*="/explore/"]');
                        const title = el.querySelector('.title, .note-title');
                        const cover = el.querySelector('img');
                        const likes = el.querySelector('.like, .count');

                        if (link) {
                            items.push({
                                note_id: link.href.match(/[a-f0-9]{24}/)?.[0] || '',
                                title: title?.textContent?.trim() || '',
                                cover: cover?.src || '',
                                likes: likes?.textContent?.trim() || '0',
                            });
                        }
                    });
                    return items;
                }
            """)

            return {
                "user": {**user_info, "user_id": uid},
                "notes": notes[:page_size],
                "page": page,
                "has_more": len(notes) >= page_size,
            }

        except Exception as e:
            logger.error(f"获取用户笔记失败: {e}")
            raise
        finally:
            await user_page.close()

    async def get_note_comments(
        self,
        note_id: str,
        cursor: str = "",
    ) -> dict:
        """获取笔记评论"""
        page = await self.browser.get_page()

        try:
            url = f"{self.settings.xhs_base_url}/explore/{note_id}"
            await page.goto(url)
            await page.wait_for_load_state("networkidle")

            # 点击展开评论
            comment_btn = page.locator('text="评论"').first
            if await comment_btn.is_visible():
                await comment_btn.click()
                await page.wait_for_timeout(1000)

            # 滚动加载更多评论
            for _ in range(3):
                await page.evaluate("document.querySelector('.comments-container, .comment-list')?.scrollBy(0, 500)")
                await page.wait_for_timeout(500)

            # 获取评论
            comments = await page.evaluate("""
                () => {
                    const items = [];
                    document.querySelectorAll('.comment-item, .parent-comment').forEach(el => {
                        const user = el.querySelector('.user-name, .username');
                        const avatar = el.querySelector('img');
                        const content = el.querySelector('.content, .comment-text');
                        const likes = el.querySelector('.like-count, .like');
                        const time = el.querySelector('.time, .date');
                        const ip = el.querySelector('.ip-location, .location');

                        items.push({
                            comment_id: el.id || Math.random().toString(36).slice(2),
                            user: {
                                nickname: user?.textContent?.trim() || '',
                                avatar: avatar?.src || '',
                            },
                            content: content?.textContent?.trim() || '',
                            liked_count: parseInt(likes?.textContent?.trim() || '0'),
                            time: time?.textContent?.trim() || '',
                            ip_location: ip?.textContent?.trim() || '',
                        });
                    });
                    return items;
                }
            """)

            return {
                "note_id": note_id,
                "comments": comments,
                "cursor": cursor,
                "has_more": len(comments) >= 20,
            }

        except Exception as e:
            logger.error(f"获取评论失败: {e}")
            raise
        finally:
            await page.close()

    async def download_resources(
        self,
        note_id: str,
        download_images: bool = True,
        download_video: bool = True,
    ) -> dict:
        """下载无水印资源"""
        # 先获取笔记详情
        note = await self.get_note_detail(note_id)

        download_dir = Path(self.settings.data_dir) / "downloads" / note_id
        download_dir.mkdir(parents=True, exist_ok=True)

        downloaded = []

        # 下载图片
        if download_images and note.get("images"):
            for i, img in enumerate(note["images"]):
                url = img.get("url", "")
                if url:
                    # 替换为无水印 URL
                    url = self._get_watermark_free_url(url)

                    file_path = download_dir / f"image_{i+1}.jpg"
                    await self._download_file(url, file_path)
                    downloaded.append(str(file_path))

        # 下载视频
        if download_video and note.get("video"):
            video_url = note["video"].get("url", "")
            if video_url:
                file_path = download_dir / "video.mp4"
                await self._download_file(video_url, file_path)
                downloaded.append(str(file_path))

        return {
            "note_id": note_id,
            "download_dir": str(download_dir),
            "files": downloaded,
        }

    def _get_watermark_free_url(self, url: str) -> str:
        """获取无水印图片 URL"""
        # 小红书图片 URL 处理
        # 移除水印参数
        if "xiaohongshu.com" in url or "xhscdn.com" in url:
            # 替换为原图
            url = url.replace("/cdns/", "/cos/")
            # 移除水印相关参数
            if "?" in url:
                base, params = url.split("?", 1)
                # 过滤掉水印参数
                clean_params = "&".join([
                    p for p in params.split("&")
                    if "watermark" not in p.lower()
                ])
                url = f"{base}?{clean_params}" if clean_params else base
        return url

    async def _download_file(self, url: str, file_path: Path):
        """下载文件"""
        async with self.client.stream("GET", url) as response:
            response.raise_for_status()
            with open(file_path, "wb") as f:
                async for chunk in response.aiter_bytes():
                    f.write(chunk)
