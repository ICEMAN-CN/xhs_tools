export interface UserInfo {
  user_id: string
  nickname: string
  avatar?: string
  red_id?: string
  desc?: string
  ip_location?: string
}

export interface ImageInfo {
  url: string
  width?: number
  height?: number
  file_id?: string
}

export interface VideoInfo {
  url: string
  cover?: string
  duration?: number
}

export interface NoteDetail {
  note_id: string
  title: string
  desc: string
  note_type: 'normal' | 'video'
  user: UserInfo
  images: ImageInfo[]
  video?: VideoInfo
  liked_count: number
  collected_count: number
  comment_count: number
  share_count: number
  tags: string[]
  publish_time?: string
  create_time?: string
  ip_location?: string
}

export interface NoteListItem {
  note_id: string
  title: string
  cover: string
  user: UserInfo
  liked_count: number
  note_type: 'normal' | 'video'
}

export interface SearchParams {
  keyword: string
  page: number
  page_size: number
  sort_type: string
}

export interface CommentInfo {
  comment_id: string
  content: string
  user: UserInfo
  liked_count: number
  sub_comment_count: number
  create_time?: string
  ip_location?: string
}
