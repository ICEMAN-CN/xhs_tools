// 仪表盘统计数据
export interface DashboardStats {
  total_notes: number
  total_likes: number
  total_collects: number
  total_comments: number
  total_shares: number
  avg_likes: number
  avg_collects: number
  video_count: number
  normal_count: number
}

// 标签统计数据
export interface TagStats {
  tag: string
  count: number
  avg_likes: number
  avg_collects: number
  total_engagement: number
}

// 内容类型统计
export interface ContentTypeStats {
  note_type: string
  count: number
  percentage: number
  avg_engagement: number
}

// 小时分布数据
export interface HourlyDistribution {
  hour: number
  count: number
  avg_engagement: number
}

// 星期分布数据
export interface WeeklyDistribution {
  weekday: number
  weekday_name: string
  count: number
  avg_engagement: number
}

// 时间分布统计
export interface TimeDistributionStats {
  hourly: HourlyDistribution[]
  weekly: WeeklyDistribution[]
}

// 创作者统计
export interface CreatorStats {
  user_id: string
  nickname: string
  note_count: number
  total_likes: number
  total_collects: number
  avg_engagement: number
  ip_location?: string
}

// 互动趋势数据点
export interface EngagementTrend {
  date: string
  likes: number
  collects: number
  comments: number
  shares: number
  note_count: number
}

// 内容长度统计
export interface ContentLengthStats {
  length_range: string
  count: number
  avg_engagement: number
  percentage: number
}
