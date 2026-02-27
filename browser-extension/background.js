// background.js - Service Worker 后台脚本

// 监听来自 popup 和 content script 的消息
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  handleMessage(request, sender, sendResponse)
  return true // 保持消息通道开放
})

async function handleMessage(request, sender, sendResponse) {
  switch (request.action) {
    case 'crawlNote':
      const noteData = await crawlNote(request.noteId)
      sendResponse(noteData)
      break

    case 'downloadImages':
      const imageResult = await downloadImages(request.noteId)
      sendResponse(imageResult)
      break

    case 'downloadVideo':
      const videoResult = await downloadVideo(request.noteId)
      sendResponse(videoResult)
      break

    case 'quickCrawl':
      // 快速采集，从 content script 发来
      const result = await crawlNote(request.noteId)
      if (result.success) {
        // 保存到存储
        const { notes } = await chrome.storage.local.get('notes')
        await chrome.storage.local.set({
          notes: [...(notes || []), result.data],
        })
        // 显示通知
        chrome.notifications.create({
          type: 'basic',
          iconUrl: 'icons/icon48.png',
          title: '采集成功',
          message: result.data.title || '笔记已保存',
        })
      }
      break

    default:
      sendResponse({ success: false, error: '未知操作' })
  }
}

// 采集笔记
async function crawlNote(noteId) {
  try {
    // 向后端 API 发送请求
    const response = await fetch(`http://localhost:8000/api/v1/crawler/note`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: noteId }),
    })

    const data = await response.json()

    if (data.code === 0) {
      return { success: true, data: data.data }
    } else {
      return { success: false, error: data.message }
    }
  } catch (error) {
    return { success: false, error: error.message }
  }
}

// 下载图片
async function downloadImages(noteId) {
  try {
    // 先采集获取图片 URL
    const response = await fetch(`http://localhost:8000/api/v1/crawler/download/${noteId}?download_images=true&download_video=false`)
    const data = await response.json()

    if (data.code === 0 && data.data?.files) {
      // 触发下载
      for (const fileUrl of data.data.files) {
        chrome.downloads.download({
          url: `http://localhost:8000${fileUrl}`,
          filename: `xhs_tools/${noteId}/${fileUrl.split('/').pop()}`,
        })
      }
      return { success: true, count: data.data.files.length }
    }

    return { success: false, error: data.message }
  } catch (error) {
    return { success: false, error: error.message }
  }
}

// 下载视频
async function downloadVideo(noteId) {
  try {
    const response = await fetch(`http://localhost:8000/api/v1/crawler/download/${noteId}?download_images=false&download_video=true`)
    const data = await response.json()

    if (data.code === 0 && data.data?.files) {
      for (const fileUrl of data.data.files) {
        chrome.downloads.download({
          url: `http://localhost:8000${fileUrl}`,
          filename: `xhs_tools/${noteId}/${fileUrl.split('/').pop()}`,
        })
      }
      return { success: true }
    }

    return { success: false, error: data.message }
  } catch (error) {
    return { success: false, error: error.message }
  }
}

// 安装事件
chrome.runtime.onInstalled.addListener((details) => {
  if (details.reason === 'install') {
    // 首次安装，打开设置页面
    chrome.runtime.openOptionsPage()
  }
})
