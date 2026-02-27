// popup.js - 浏览器插件弹窗逻辑

const API_BASE = 'http://localhost:8000/api/v1'

document.addEventListener('DOMContentLoaded', async () => {
  const statusEl = document.getElementById('status')
  const noteInfoEl = document.getElementById('noteInfo')
  const noteTitleEl = document.getElementById('noteTitle')
  const crawlBtn = document.getElementById('crawlNote')
  const downloadImagesBtn = document.getElementById('downloadImages')
  const downloadVideoBtn = document.getElementById('downloadVideo')
  const openDashboardBtn = document.getElementById('openDashboard')
  const openSettingsBtn = document.getElementById('openSettings')
  const totalNotesEl = document.getElementById('totalNotes')
  const totalLikesEl = document.getElementById('totalLikes')
  const totalCollectsEl = document.getElementById('totalCollects')
  const recentNotesEl = document.getElementById('recentNotes')

  // 检查当前页面
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true })
  const isNotePage = tab.url?.includes('/explore/')
  const noteId = isNotePage ? extractNoteId(tab.url) : null

  // 并行加载数据
  updateStatus()
  updateNoteInfo()
  loadStats()
  loadRecentNotes()

  // 更新登录状态
  async function updateStatus() {
    try {
      const { isLoggedIn } = await chrome.storage.local.get('isLoggedIn')
      if (isLoggedIn) {
        statusEl.textContent = '已登录'
        statusEl.className = 'status logged-in'
      } else {
        statusEl.textContent = '未登录，请扫码登录'
        statusEl.className = 'status logged-out'
      }
    } catch (error) {
      statusEl.textContent = '状态未知'
    }
  }

  // 更新笔记信息
  async function updateNoteInfo() {
    if (!isNotePage) {
      crawlBtn.disabled = true
      downloadImagesBtn.disabled = true
      downloadVideoBtn.disabled = true
      return
    }

    try {
      // 从 content script 获取笔记信息
      const response = await chrome.tabs.sendMessage(tab.id, { action: 'getNoteInfo' })
      if (response && response.title) {
        noteTitleEl.textContent = response.title
        noteInfoEl.classList.remove('hidden')
        crawlBtn.disabled = false
        downloadImagesBtn.disabled = !response.hasImages
        downloadVideoBtn.disabled = !response.hasVideo
      }
    } catch (error) {
      console.error('获取笔记信息失败', error)
    }
  }

  // 加载统计数据
  async function loadStats() {
    try {
      const response = await chrome.runtime.sendMessage({ action: 'getStats' })
      if (response?.success && response.data) {
        totalNotesEl.textContent = response.data.total || 0
        totalLikesEl.textContent = formatNumber(response.data.total_likes || 0)
        totalCollectsEl.textContent = formatNumber(response.data.total_collects || 0)
      } else {
        totalNotesEl.textContent = '0'
        totalLikesEl.textContent = '0'
        totalCollectsEl.textContent = '0'
      }
    } catch (error) {
      console.error('获取统计失败', error)
      totalNotesEl.textContent = '-'
      totalLikesEl.textContent = '-'
      totalCollectsEl.textContent = '-'
    }
  }

  // 加载最近笔记
  async function loadRecentNotes() {
    try {
      const response = await fetch(`${API_BASE}/notes/list?page=1&page_size=5`)
      const data = await response.json()

      if (data.code === 0 && data.data?.items?.length > 0) {
        renderNoteList(data.data.items)
      } else {
        recentNotesEl.innerHTML = '<div class="empty-list">暂无保存的笔记</div>'
      }
    } catch (error) {
      console.error('获取最近笔记失败', error)
      recentNotesEl.innerHTML = '<div class="empty-list">加载失败，请检查后端服务</div>'
    }
  }

  // 渲染笔记列表
  function renderNoteList(notes) {
    recentNotesEl.innerHTML = notes.map(note => {
      const thumb = note.images?.[0]?.url || ''
      const title = note.title || '无标题'
      const likes = note.interactInfo?.likedCount || note.liked_count || 0
      const noteId = note.note_id || note.noteId || ''

      return `
        <div class="note-item" data-note-id="${noteId}">
          <img class="note-thumb" src="${thumb}" onerror="this.style.display='none'" />
          <div class="note-content">
            <div class="note-title">${escapeHtml(title)}</div>
            <div class="note-meta">${formatNumber(likes)} 点赞</div>
          </div>
        </div>
      `
    }).join('')

    // 绑定点击事件
    recentNotesEl.querySelectorAll('.note-item').forEach(item => {
      item.addEventListener('click', () => {
        const noteId = item.dataset.noteId
        if (noteId) {
          chrome.tabs.create({ url: `https://www.xiaohongshu.com/explore/${noteId}` })
        }
      })
    })
  }

  // 采集笔记
  crawlBtn.addEventListener('click', async () => {
    if (!noteId) return

    crawlBtn.textContent = '采集中...'
    crawlBtn.disabled = true

    try {
      // 发送采集请求到后台
      const response = await chrome.runtime.sendMessage({
        action: 'crawlNote',
        noteId,
      })

      if (response.success) {
        statusEl.textContent = '采集成功'
        // 保存到本地存储
        const { notes } = await chrome.storage.local.get('notes')
        await chrome.storage.local.set({
          notes: [...(notes || []), response.data],
        })
        // 刷新统计
        loadStats()
        loadRecentNotes()
      } else {
        statusEl.textContent = '采集失败: ' + response.error
      }
    } catch (error) {
      statusEl.textContent = '采集失败'
    }

    crawlBtn.textContent = '采集当前笔记'
    crawlBtn.disabled = false
  })

  // 下载图片
  downloadImagesBtn.addEventListener('click', async () => {
    const response = await chrome.runtime.sendMessage({
      action: 'downloadImages',
      noteId,
    })

    if (response.success) {
      statusEl.textContent = '下载已开始'
    }
  })

  // 下载视频
  downloadVideoBtn.addEventListener('click', async () => {
    const response = await chrome.runtime.sendMessage({
      action: 'downloadVideo',
      noteId,
    })

    if (response.success) {
      statusEl.textContent = '下载已开始'
    }
  })

  // 打开管理面板
  openDashboardBtn.addEventListener('click', () => {
    chrome.tabs.create({ url: 'http://localhost:5173' })
  })

  // 打开设置
  openSettingsBtn.addEventListener('click', () => {
    chrome.runtime.openOptionsPage()
  })

  // 辅助函数
  function extractNoteId(url) {
    const match = url.match(/[a-f0-9]{24}/)
    return match ? match[0] : null
  }

  function formatNumber(num) {
    if (num >= 10000) {
      return (num / 10000).toFixed(1) + 'w'
    }
    return num.toString()
  }

  function escapeHtml(text) {
    const div = document.createElement('div')
    div.textContent = text
    return div.innerHTML
  }
})
