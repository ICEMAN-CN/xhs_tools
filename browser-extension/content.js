// content.js - 内容脚本，注入到小红书页面

(function () {
  'use strict'

  const API_BASE = 'http://localhost:8000/api/v1'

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
      case 'getSelectedNotes':
        sendResponse(getSelectedNotes())
        break
    }
    return true
  })

  // 检测页面类型
  function detectPageType() {
    const path = window.location.pathname
    if (path.includes('/explore/')) return 'note-detail'
    if (path.includes('/search_result') || path.includes('/search_result/')) return 'search-results'
    return 'other'
  }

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
        note_id: note.noteId,
        noteId: note.noteId,
        title: note.title,
        desc: note.desc,
        type: note.type,
        user: {
          user_id: note.user?.userId,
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
      note_id: extractNoteId(window.location.href),
      noteId: extractNoteId(window.location.href),
      title: titleEl?.textContent?.trim() || '',
      desc: descEl?.textContent?.trim() || '',
      user: {
        nickname: authorEl?.textContent?.trim() || '',
      },
      images: getImageUrls().map(url => ({ url })),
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

  // ========== 直接保存到后端 ==========

  async function saveNoteDirect(noteData) {
    try {
      const response = await chrome.runtime.sendMessage({
        action: 'saveNote',
        data: noteData
      })
      return response
    } catch (error) {
      console.error('保存笔记失败', error)
      return { success: false, error: error.message }
    }
  }

  // ========== 浮动按钮 ==========

  function injectFloatingButton() {
    // 检查是否已存在
    if (document.getElementById('xhs-tools-float-btn')) return

    const btn = document.createElement('div')
    btn.id = 'xhs-tools-float-btn'
    btn.innerHTML = '📥'
    btn.title = '保存到 XHS Tools'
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
      transition: transform 0.2s, background 0.2s;
    `

    btn.addEventListener('click', async () => {
      btn.innerHTML = '⏳'
      btn.style.background = '#999'

      try {
        const noteData = getNoteData()
        if (!noteData || !noteData.note_id) {
          showNotification('获取笔记数据失败', 'error')
          return
        }

        const result = await saveNoteDirect(noteData)
        if (result.success) {
          showNotification('保存成功', 'success')
          btn.innerHTML = '✅'
          btn.style.background = '#52c41a'
          setTimeout(() => {
            btn.innerHTML = '📥'
            btn.style.background = '#ff2442'
          }, 2000)
        } else {
          const errorMsg = result.error || '保存失败'
          if (errorMsg.includes('已存在')) {
            showNotification('笔记已存在', 'warning')
            btn.innerHTML = '📁'
          } else {
            showNotification(errorMsg, 'error')
            btn.innerHTML = '❌'
          }
          setTimeout(() => {
            btn.innerHTML = '📥'
            btn.style.background = '#ff2442'
          }, 2000)
        }
      } catch (error) {
        showNotification('保存失败: ' + error.message, 'error')
        btn.innerHTML = '📥'
        btn.style.background = '#ff2442'
      }
    })

    document.body.appendChild(btn)
  }

  // ========== 批量选择 UI (搜索页面) ==========

  let selectedNotes = new Set()
  let batchBar = null

  function injectBatchSelectionUI() {
    // 检查是否已注入
    if (document.getElementById('xhs-tools-batch-container')) return

    // 创建批量操作栏
    batchBar = document.createElement('div')
    batchBar.id = 'xhs-tools-batch-bar'
    batchBar.className = 'xhs-tools-batch-bar'
    batchBar.innerHTML = `
      <div class="batch-info">
        已选择 <span id="xhs-tools-selected-count">0</span> 个笔记
      </div>
      <div class="batch-actions">
        <button id="xhs-tools-select-all" class="batch-btn">全选</button>
        <button id="xhs-tools-batch-save" class="batch-btn primary">批量保存</button>
        <button id="xhs-tools-clear" class="batch-btn">清除选择</button>
      </div>
    `
    document.body.appendChild(batchBar)

    // 绑定事件
    document.getElementById('xhs-tools-select-all').addEventListener('click', toggleSelectAll)
    document.getElementById('xhs-tools-batch-save').addEventListener('click', batchSaveNotes)
    document.getElementById('xhs-tools-clear').addEventListener('click', clearSelection)

    // 为笔记卡片添加复选框
    addCheckboxesToCards()

    // 监听 DOM 变化，处理动态加载的卡片
    observeCardChanges()
  }

  function addCheckboxesToCards() {
    // 搜索结果的卡片选择器
    const cardSelectors = [
      '.search-result-item',
      '[class*="note-item"]',
      '[class*="NoteItem"]',
      '.feeds-page section a[href*="/explore/"]',
      '.search-result a[href*="/explore/"]'
    ]

    cardSelectors.forEach(selector => {
      document.querySelectorAll(selector).forEach(card => {
        if (card.querySelector('.xhs-tools-checkbox')) return

        const href = card.getAttribute('href') || card.querySelector('a')?.getAttribute('href')
        const noteId = extractNoteId(href || '')
        if (!noteId) return

        const checkbox = document.createElement('div')
        checkbox.className = 'xhs-tools-checkbox'
        checkbox.dataset.noteId = noteId
        checkbox.innerHTML = `<input type="checkbox" />`
        checkbox.style.cssText = `
          position: absolute;
          top: 8px;
          left: 8px;
          z-index: 100;
          background: white;
          border-radius: 4px;
          padding: 2px;
        `

        // 确保父元素是相对定位
        const parent = card.closest('[class*="item"], [class*="card"]') || card
        if (getComputedStyle(parent).position === 'static') {
          parent.style.position = 'relative'
        }

        const input = checkbox.querySelector('input')
        input.addEventListener('change', (e) => {
          e.stopPropagation()
          if (e.target.checked) {
            selectedNotes.add(noteId)
            parent.classList.add('xhs-tools-selected')
          } else {
            selectedNotes.delete(noteId)
            parent.classList.remove('xhs-tools-selected')
          }
          updateBatchBar()
        })

        parent.appendChild(checkbox)
      })
    })
  }

  function toggleSelectAll() {
    const checkboxes = document.querySelectorAll('.xhs-tools-checkbox input')
    const allChecked = Array.from(checkboxes).every(cb => cb.checked)

    checkboxes.forEach(cb => {
      cb.checked = !allChecked
      const noteId = cb.parentElement.dataset.noteId
      const card = cb.closest('[class*="item"], [class*="card"]')

      if (!allChecked) {
        selectedNotes.add(noteId)
        card?.classList.add('xhs-tools-selected')
      } else {
        selectedNotes.delete(noteId)
        card?.classList.remove('xhs-tools-selected')
      }
    })

    updateBatchBar()
  }

  function clearSelection() {
    selectedNotes.clear()
    document.querySelectorAll('.xhs-tools-checkbox input').forEach(cb => {
      cb.checked = false
    })
    document.querySelectorAll('.xhs-tools-selected').forEach(el => {
      el.classList.remove('xhs-tools-selected')
    })
    updateBatchBar()
  }

  function updateBatchBar() {
    const count = selectedNotes.size
    const countEl = document.getElementById('xhs-tools-selected-count')
    if (countEl) countEl.textContent = count

    if (batchBar) {
      if (count > 0) {
        batchBar.classList.add('visible')
      } else {
        batchBar.classList.remove('visible')
      }
    }
  }

  function getSelectedNotes() {
    return Array.from(selectedNotes)
  }

  async function batchSaveNotes() {
    if (selectedNotes.size === 0) {
      showNotification('请先选择笔记', 'warning')
      return
    }

    const saveBtn = document.getElementById('xhs-tools-batch-save')
    saveBtn.textContent = '保存中...'
    saveBtn.disabled = true

    try {
      // 从 __INITIAL_STATE__ 获取搜索结果数据
      const notes = []
      const state = window.__INITIAL_STATE__

      if (state?.searchResult?.notes) {
        // 从搜索结果中提取数据
        for (const noteId of selectedNotes) {
          const noteData = state.searchResult.notes.find(n =>
            n.id === noteId || n.noteId === noteId
          )
          if (noteData) {
            notes.push({
              note_id: noteId,
              noteId: noteId,
              title: noteData.title || noteData.displayTitle || '',
              desc: noteData.desc || '',
              type: noteData.type,
              user: {
                user_id: noteData.user?.userId,
                userId: noteData.user?.userId,
                nickname: noteData.user?.nickname || '',
              },
              images: (noteData.imageList || []).map(img => ({
                url: img.urlDefault || img.url || ''
              })),
              interactInfo: {
                likedCount: noteData.interactInfo?.likedCount || 0,
                collectedCount: noteData.interactInfo?.collectedCount || 0,
                commentCount: noteData.interactInfo?.commentCount || 0,
              },
            })
          }
        }
      }

      if (notes.length === 0) {
        showNotification('无法获取笔记数据，请尝试打开笔记详情页', 'warning')
        saveBtn.textContent = '批量保存'
        saveBtn.disabled = false
        return
      }

      const result = await chrome.runtime.sendMessage({
        action: 'batchSaveNotes',
        notes: notes
      })

      if (result.success) {
        const data = result.data
        showNotification(`成功保存 ${data.saved}/${data.total} 个笔记`, 'success')
        clearSelection()
      } else {
        showNotification(result.error || '保存失败', 'error')
      }
    } catch (error) {
      showNotification('保存失败: ' + error.message, 'error')
    }

    saveBtn.textContent = '批量保存'
    saveBtn.disabled = false
  }

  function observeCardChanges() {
    const observer = new MutationObserver((mutations) => {
      let shouldAddCheckboxes = false
      mutations.forEach((mutation) => {
        if (mutation.addedNodes.length > 0) {
          shouldAddCheckboxes = true
        }
      })
      if (shouldAddCheckboxes) {
        setTimeout(addCheckboxesToCards, 500)
      }
    })

    observer.observe(document.body, {
      childList: true,
      subtree: true
    })
  }

  // ========== 通知提示 ==========

  function showNotification(message, type = 'info') {
    // 移除已有的通知
    const existing = document.getElementById('xhs-tools-notification')
    if (existing) existing.remove()

    const notification = document.createElement('div')
    notification.id = 'xhs-tools-notification'
    notification.textContent = message
    notification.style.cssText = `
      position: fixed;
      top: 20px;
      left: 50%;
      transform: translateX(-50%);
      padding: 12px 24px;
      border-radius: 8px;
      color: white;
      font-size: 14px;
      z-index: 999999;
      animation: fadeIn 0.3s ease;
      box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    `

    switch (type) {
      case 'success':
        notification.style.background = '#52c41a'
        break
      case 'error':
        notification.style.background = '#ff4d4f'
        break
      case 'warning':
        notification.style.background = '#faad14'
        break
      default:
        notification.style.background = '#1890ff'
    }

    document.body.appendChild(notification)

    setTimeout(() => {
      notification.style.opacity = '0'
      notification.style.transition = 'opacity 0.3s'
      setTimeout(() => notification.remove(), 300)
    }, 3000)
  }

  // ========== 初始化 ==========

  function init() {
    const pageType = detectPageType()

    if (pageType === 'note-detail') {
      injectFloatingButton()
    } else if (pageType === 'search-results') {
      // 延迟注入，等待页面加载
      setTimeout(() => {
        injectBatchSelectionUI()
      }, 1000)
    }
  }

  // 页面加载完成后初始化
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init)
  } else {
    init()
  }
})()
