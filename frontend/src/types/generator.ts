export type ContentType = 'daily' | 'tutorial' | 'review' | 'vlog'

export interface GenerateRequest {
  topic: string
  style: ContentType
  reference_note_ids?: string[]
  stream?: boolean
}

export interface GenerateResponse {
  title: string
  content: string
  tags: string[]
}

export interface TitleOptimizeRequest {
  title: string
}

export interface TitleOptimizeResponse {
  titles: string[]
}

export interface TagRecommendRequest {
  content: string
}

export interface TagRecommendResponse {
  tags: string[]
}

export interface RewriteRequest {
  content: string
  stream?: boolean
}

export interface RewriteResponse {
  content: string
}

export interface AIStatusResponse {
  provider: string
  model: string
  available: boolean
  configured: boolean
}
