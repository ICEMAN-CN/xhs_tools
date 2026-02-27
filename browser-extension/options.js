// options.js - 设置页面逻辑

document.addEventListener('DOMContentLoaded', async () => {
  const apiUrlInput = document.getElementById('apiUrl')
  const proxyUrlInput = document.getElementById('proxyUrl')
  const syncEnabledInput = document.getElementById('syncEnabled')
  const saveBtn = document.getElementById('saveBtn')
  const statusEl = document.getElementById('status')

  // 加载保存的设置
  const settings = await chrome.storage.local.get(['apiUrl', 'proxyUrl', 'syncEnabled'])
  if (settings.apiUrl) apiUrlInput.value = settings.apiUrl
  if (settings.proxyUrl) proxyUrlInput.value = settings.proxyUrl
  if (settings.syncEnabled !== undefined) syncEnabledInput.checked = settings.syncEnabled

  // 保存设置
  saveBtn.addEventListener('click', async () => {
    const settings = {
      apiUrl: apiUrlInput.value,
      proxyUrl: proxyUrlInput.value,
      syncEnabled: syncEnabledInput.checked,
    }

    try {
      await chrome.storage.local.set(settings)
      showStatus('设置已保存', 'success')
    } catch (error) {
      showStatus('保存失败: ' + error.message, 'error')
    }
  })

  function showStatus(message, type) {
    statusEl.textContent = message
    statusEl.className = 'status ' + type
    statusEl.style.display = 'block'
    setTimeout(() => {
      statusEl.style.display = 'none'
    }, 3000)
  }
})
