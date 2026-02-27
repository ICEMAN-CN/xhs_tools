import api from './api'
import type {
  GenerateRequest,
  GenerateResponse,
  TitleOptimizeRequest,
  TitleOptimizeResponse,
  TagRecommendRequest,
  TagRecommendResponse,
  RewriteRequest,
  RewriteResponse,
  AIStatusResponse,
} from '../types/generator'

const GENERATOR_BASE = '/generator'

// SSE 流处理回调类型
interface SSECallbacks {
  onChunk: (chunk: string) => void
  onDone: () => void
  onError: (error: string) => void
}

// 最大内容长度限制
const MAX_CONTENT_LENGTH = 50000

/**
 * 通用 SSE 流处理函数
 */
async function handleSSEStream(
  url: string,
  body: object,
  callbacks: SSECallbacks
): Promise<void> {
  const { onChunk, onDone, onError } = callbacks

  try {
    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    })

    if (!response.ok) {
      const error = await response.json()
      onError(error.detail || '请求失败')
      return
    }

    const reader = response.body?.getReader()
    if (!reader) {
      onError('无法获取响应流')
      return
    }

    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          if (data === '[DONE]') {
            onDone()
            return
          }
          if (data.startsWith('[ERROR]')) {
            onError(data.slice(7).trim())
            return
          }
          onChunk(data)
        }
      }
    }

    onDone()
  } catch (error) {
    onError(error instanceof Error ? error.message : '未知错误')
  }
}

export const generatorApi = {
  /**
   * 获取 AI 服务状态
   */
  async getStatus(): Promise<AIStatusResponse> {
    return api.get(`${GENERATOR_BASE}/status`)
  },

  /**
   * 生成笔记（非流式）
   */
  async generate(request: GenerateRequest): Promise<GenerateResponse> {
    return api.post(`${GENERATOR_BASE}/generate`, { ...request, stream: false })
  },

  /**
   * 生成笔记（流式）
   */
  async generateStream(
    request: GenerateRequest,
    onChunk: (chunk: string) => void,
    onDone: () => void,
    onError: (error: string) => void
  ): Promise<void> {
    let contentLength = 0

    await handleSSEStream(
      `/api/v1${GENERATOR_BASE}/generate`,
      { ...request, stream: true },
      {
        onChunk: (chunk) => {
          contentLength += chunk.length
          if (contentLength > MAX_CONTENT_LENGTH) {
            onError('内容超出长度限制')
            return
          }
          onChunk(chunk)
        },
        onDone,
        onError,
      }
    )
  },

  /**
   * 改写内容（非流式）
   */
  async rewrite(request: RewriteRequest): Promise<RewriteResponse> {
    return api.post(`${GENERATOR_BASE}/rewrite`, { ...request, stream: false })
  },

  /**
   * 改写内容（流式）
   */
  async rewriteStream(
    request: RewriteRequest,
    onChunk: (chunk: string) => void,
    onDone: () => void,
    onError: (error: string) => void
  ): Promise<void> {
    let contentLength = 0

    await handleSSEStream(
      `/api/v1${GENERATOR_BASE}/rewrite`,
      { ...request, stream: true },
      {
        onChunk: (chunk) => {
          contentLength += chunk.length
          if (contentLength > MAX_CONTENT_LENGTH) {
            onError('内容超出长度限制')
            return
          }
          onChunk(chunk)
        },
        onDone,
        onError,
      }
    )
  },

  /**
   * 优化标题
   */
  async optimizeTitle(request: TitleOptimizeRequest): Promise<TitleOptimizeResponse> {
    return api.post(`${GENERATOR_BASE}/title`, request)
  },

  /**
   * 推荐标签
   */
  async recommendTags(request: TagRecommendRequest): Promise<TagRecommendResponse> {
    return api.post(`${GENERATOR_BASE}/tags`, request)
  },
}

export default generatorApi
