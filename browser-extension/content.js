// content.js - 内容脚本，注入到小红书页面

(function () {
  'use strict'

  // 监听来自 popup 的消息
  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    switch (request.action) {
      case 'getNoteInfo':
        sendResponse(getNoteInfo())
        break
      case 'getNoteData':
        sendResponse(getNoteData())
        break
      case 'getImageUrls':
        sendResponse(getImageUrls())
        break
      case 'getVideoUrl':
        sendResponse(getVideoUrl())
        break
    }
    return true
  })

  // 获取笔记基础信息
  function getNoteInfo() {
    const titleEl = document.querySelector('.title, #detail-title, [class*="title"]')
    const title = titleEl?.textContent?.trim() || ''

    // 检查是否有图片
    const images = document.querySelectorAll('.note-image img, .swiper-slide img, [class*="image"] img')
    const hasImages = images.length > 0

    // 检查是否有视频
    const video = document.querySelector('video')
    const hasVideo = !!video

    return {
      title,
      hasImages,
      hasVideo,
      noteId: extractNoteId(window.location.href),
    }
  }

  // 获取完整笔记数据
  function getNoteData() {
    // 尝试从页面全局变量获取数据
    if (window.__INITIAL_STATE__) {
      return parseInitialState(window.__INITIAL_STATE__)
    }

    // 从 DOM 解析
    return parseFromDOM()
  }

  // 解析 __INITIAL_STATE__
  function parseInitialState(state) {
    try {
      const note = state.note?.noteDetail?.note || state.note || {}

      return {
        noteId: note.noteId,
        title: note.title,
        desc: note.desc,
        type: note.type,
        user: {
          userId: note.user?.userId,
          nickname: note.user?.nickname,
          avatar: note.user?.image,
        },
        images: (note.imageList || []).map((img) => ({
          url: img.urlDefault || img.url,
          width: img.width,
          height: img.height,
        })),
        video: note.video
          ? {
              url: note.video?.media?.stream?.h264?.[0]?.masterUrl,
              cover: note.video?.image,
              duration: note.video?.duration,
            }
          : null,
        interactInfo: {
          likedCount: note.interactInfo?.likedCount || 0,
          collectedCount: note.interactInfo?.collectedCount || 0,
          commentCount: note.interactInfo?.commentCount || 0,
        },
        tags: (note.tagList || []).map((t) => t.name),
      }
    } catch (error) {
      console.error('解析数据失败', error)
      return null
    }
  }

  // 从 DOM 解析
  function parseFromDOM() {
    const titleEl = document.querySelector('.title, #detail-title')
    const descEl = document.querySelector('.desc, #detail-desc')
    const authorEl = document.querySelector('.author-wrapper .username, .user-nickname')

    return {
      noteId: extractNoteId(window.location.href),
      title: titleEl?.textContent?.trim() || '',
      desc: descEl?.textContent?.trim() || '',
      user: {
        nickname: authorEl?.textContent?.trim() || '',
      },
      images: getImageUrls(),
    }
  }

  // 获取图片 URL 列表（无水印）
  function getImageUrls() {
    const urls = []

    // 尝试从 __INITIAL_STATE__ 获取
    if (window.__INITIAL_STATE__?.note?.noteDetail?.note?.imageList) {
      const images = window.__INITIAL_STATE__.note.noteDetail.note.imageList
      images.forEach((img) => {
        let url = img.urlDefault || img.url || ''
        url = removeWatermark(url)
        if (url) urls.push(url)
      })
      return urls
    }

    // 从 DOM 获取
    const images = document.querySelectorAll('.note-image img, .swiper-slide img')
    images.forEach((img) => {
      let url = img.src || img.dataset.src || ''
      url = removeWatermark(url)
      if (url) urls.push(url)
    })

    return urls
  }

  // 获取视频 URL
  function getVideoUrl() {
    // 尝试从 __INITIAL_STATE__ 获取
    if (window.__INITIAL_STATE__?.note?.noteDetail?.note?.video) {
      const video = window.__INITIAL_STATE__.note.noteDetail.note.video
      return video?.media?.stream?.h264?.[0]?.masterUrl || null
    }

    // 从 video 元素获取
    const videoEl = document.querySelector('video')
    return videoEl?.src || null
  }

  // 移除水印参数
  function removeWatermark(url) {
    if (!url) return url
    // 替换为原图
    url = url.replace('/cdns/', '/cos/')
    // 移除水印参数
    if (url.includes('?')) {
      const [base, params] = url.split('?')
      const cleanParams = params
        .split('&')
        .filter((p) => !p.toLowerCase().includes('watermark'))
        .join('&')
      return cleanParams ? `${base}?${cleanParams}` : base
    }
    return url
  }

  // 从 URL 提取笔记 ID
  function extractNoteId(url) {
    const match = url.match(/[a-f0-9]{24}/)
    return match ? match[0] : null
  }

  // 注入浮动按钮（可选）
  function injectFloatingButton() {
    const btn = document.createElement('div')
    btn.id = 'xhs-tools-float-btn'
    btn.innerHTML = '📥'
    btn.style.cssText = `
      position: fixed;
      right: 20px;
      bottom: 100px;
      width: 48px;
      height: 48px;
      background: #ff2442;
      color: white;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      box-shadow: 0 2px 8px rgba(0,0,0,0.15);
      z-index: 99999;
      font-size: 20px;
    `
    btn.addEventListener('click', () => {
      chrome.runtime.sendMessage({ action: 'quickCrawl', noteId: extractNoteId(window.location.href) })
    })
    document.body.appendChild(btn)
  }

  // 在笔记页面注入浮动按钮
  if (window.location.pathname.includes('/explore/')) {
    injectFloatingButton()
  }
})()
