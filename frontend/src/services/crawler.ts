import api from './api'
import { NoteDetail, NoteListItem, SearchParams } from '../types/note'
import {
  DashboardStats,
  TagStats,
  ContentTypeStats,
  TimeDistributionStats,
  CreatorStats,
  EngagementTrend,
  ContentLengthStats,
} from '../types/analytics'

// 认证相关
export const authApi = {
  // 获取登录二维码
  getQrcode: () => api.get<{ logged_in: boolean; qrcode_url?: string; message?: string }>('/auth/qrcode'),

  // 检查登录状态
  checkLogin: () => api.get<{ logged_in: boolean }>('/auth/status'),

  // 设置 Cookie
  setCookie: (cookie: string) => api.post('/auth/cookie', null, { params: { cookie } }),

  // 清除 Cookie
  clearCookie: () => api.delete('/auth/cookie'),
}

// 爬虫相关
export const crawlerApi = {
  // 采集笔记详情
  crawlNote: (url: string) => api.post<NoteDetail>('/crawler/note', { url }),

  // 搜索笔记
  searchNotes: (params: SearchParams) =>
    api.post<{ keyword: string; items: NoteListItem[]; has_more: boolean }>('/crawler/search', params),

  // 采集用户笔记
  crawlUserNotes: (userId: string, page = 1, pageSize = 20) =>
    api.post('/crawler/user', { user_id: userId, page, page_size: pageSize }),

  // 采集评论
  crawlComments: (noteId: string, cursor = '') =>
    api.post('/crawler/comments', { note_id: noteId, cursor }),

  // 下载资源
  downloadResources: (noteId: string, downloadImages = true, downloadVideo = true) =>
    api.get(`/crawler/download/${noteId}`, {
      params: { download_images: downloadImages, download_video: downloadVideo },
    }),
}

// 笔记管理
export const notesApi = {
  // 获取笔记列表
  listNotes: (page = 1, pageSize = 20, keyword?: string) =>
    api.get('/notes/list', { params: { page, page_size: pageSize, keyword } }),

  // 获取笔记详情
  getNote: (noteId: string) => api.get<NoteDetail>(`/notes/${noteId}`),

  // 删除笔记
  deleteNote: (noteId: string) => api.delete(`/notes/${noteId}`),
}

// 导出相关
export const exportApi = {
  // 导出笔记
  exportNotes: (noteIds: string[], format: 'json' | 'csv' | 'excel' = 'json') =>
    api.post('/export/notes', noteIds, { params: { format } }),

  // 导出搜索结果
  exportSearchResults: (keyword: string, format: 'json' | 'csv' | 'excel' = 'json', maxCount = 100) =>
    api.post('/export/search-results', null, {
      params: { keyword, format, max_count: maxCount },
    }),

  // 获取下载链接
  getDownloadUrl: (filename: string) => `/api/v1/export/download/${filename}`,
}

// 数据分析相关
export const analyticsApi = {
  // 获取仪表盘统计
  getDashboard: (startDate?: string, endDate?: string) =>
    api.get<DashboardStats>('/analytics/dashboard', {
      params: { start_date: startDate, end_date: endDate },
    }),

  // 获取互动趋势
  getEngagementTrends: (startDate?: string, endDate?: string) =>
    api.get<EngagementTrend[]>('/analytics/engagement', {
      params: { start_date: startDate, end_date: endDate },
    }),

  // 获取标签分析
  getTagAnalysis: (limit = 20, startDate?: string, endDate?: string) =>
    api.get<TagStats[]>('/analytics/tags', {
      params: { limit, start_date: startDate, end_date: endDate },
    }),

  // 获取内容类型分布
  getContentTypeStats: (startDate?: string, endDate?: string) =>
    api.get<ContentTypeStats[]>('/analytics/content-types', {
      params: { start_date: startDate, end_date: endDate },
    }),

  // 获取时间分布
  getTimeDistribution: (startDate?: string, endDate?: string) =>
    api.get<TimeDistributionStats>('/analytics/time-distribution', {
      params: { start_date: startDate, end_date: endDate },
    }),

  // 获取创作者排行
  getCreatorAnalysis: (limit = 10, startDate?: string, endDate?: string) =>
    api.get<CreatorStats[]>('/analytics/creators', {
      params: { limit, start_date: startDate, end_date: endDate },
    }),

  // 获取内容长度分析
  getContentLengthAnalysis: (startDate?: string, endDate?: string) =>
    api.get<ContentLengthStats[]>('/analytics/content-length', {
      params: { start_date: startDate, end_date: endDate },
    }),
}
