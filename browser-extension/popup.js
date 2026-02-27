// popup.js - 浏览器插件弹窗逻辑

document.addEventListener('DOMContentLoaded', async () => {
  const statusEl = document.getElementById('status')
  const noteInfoEl = document.getElementById('noteInfo')
  const noteTitleEl = document.getElementById('noteTitle')
  const crawlBtn = document.getElementById('crawlNote')
  const downloadImagesBtn = document.getElementById('downloadImages')
  const downloadVideoBtn = document.getElementById('downloadVideo')
  const openDashboardBtn = document.getElementById('openDashboard')
  const openSettingsBtn = document.getElementById('openSettings')

  // 检查当前页面
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true })
  const isNotePage = tab.url?.includes('/explore/')
  const noteId = isNotePage ? extractNoteId(tab.url) : null

  // 更新状态
  updateStatus()
  updateNoteInfo()

  // 更新登录状态
  async function updateStatus() {
    try {
      const { isLoggedIn } = await chrome.storage.local.get('isLoggedIn')
      if (isLoggedIn) {
        statusEl.textContent = '✅ 已登录'
        statusEl.className = 'status logged-in'
      } else {
        statusEl.textContent = '⚠️ 未登录，请扫码登录'
        statusEl.className = 'status logged-out'
      }
    } catch (error) {
      statusEl.textContent = '❌ 状态未知'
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

  // 采集笔记
  crawlBtn.addEventListener('click', async () => {
    if (!noteId) return

    crawlBtn.textContent = '⏳ 采集中...'
    crawlBtn.disabled = true

    try {
      // 发送采集请求到后台
      const response = await chrome.runtime.sendMessage({
        action: 'crawlNote',
        noteId,
      })

      if (response.success) {
        statusEl.textContent = '✅ 采集成功'
        // 保存到本地存储
        const { notes } = await chrome.storage.local.get('notes')
        await chrome.storage.local.set({
          notes: [...(notes || []), response.data],
        })
      } else {
        statusEl.textContent = '❌ 采集失败: ' + response.error
      }
    } catch (error) {
      statusEl.textContent = '❌ 采集失败'
    }

    crawlBtn.textContent = '📥 采集当前笔记'
    crawlBtn.disabled = false
  })

  // 下载图片
  downloadImagesBtn.addEventListener('click', async () => {
    const response = await chrome.runtime.sendMessage({
      action: 'downloadImages',
      noteId,
    })

    if (response.success) {
      statusEl.textContent = '✅ 下载已开始'
    }
  })

  // 下载视频
  downloadVideoBtn.addEventListener('click', async () => {
    const response = await chrome.runtime.sendMessage({
      action: 'downloadVideo',
      noteId,
    })

    if (response.success) {
      statusEl.textContent = '✅ 下载已开始'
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
})
