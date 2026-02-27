import { useState, useEffect } from 'react'
import { Card, Row, Col, Statistic, DatePicker, Tabs, Table, Spin, Empty, message, Tag } from 'antd'
import {
  LikeOutlined,
  StarOutlined,
  CommentOutlined,
  FileTextOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import { Line, Bar, Pie, Column } from '@ant-design/charts'
import { analyticsApi } from '../services/crawler'
import type {
  DashboardStats,
  TagStats,
  ContentTypeStats,
  TimeDistributionStats,
  CreatorStats,
  EngagementTrend,
  ContentLengthStats,
} from '../types/analytics'

const { RangePicker } = DatePicker

function AnalyticsPage() {
  const [loading, setLoading] = useState(false)
  const [dashboardStats, setDashboardStats] = useState<DashboardStats | null>(null)
  const [engagementTrends, setEngagementTrends] = useState<EngagementTrend[]>([])
  const [tagStats, setTagStats] = useState<TagStats[]>([])
  const [contentTypeStats, setContentTypeStats] = useState<ContentTypeStats[]>([])
  const [timeDistribution, setTimeDistribution] = useState<TimeDistributionStats | null>(null)
  const [creatorStats, setCreatorStats] = useState<CreatorStats[]>([])
  const [contentLengthStats, setContentLengthStats] = useState<ContentLengthStats[]>([])
  const [dateRange, setDateRange] = useState<[string, string] | null>(null)

  useEffect(() => {
    loadData()
  }, [dateRange])

  const loadData = async () => {
    setLoading(true)
    try {
      const [startDate, endDate] = dateRange || [undefined, undefined]

      const [
        dashboardData,
        engagementData,
        tagsData,
        contentTypesData,
        timeDistData,
        creatorsData,
        contentLengthData,
      ] = await Promise.all([
        analyticsApi.getDashboard(startDate, endDate),
        analyticsApi.getEngagementTrends(startDate, endDate),
        analyticsApi.getTagAnalysis(20, startDate, endDate),
        analyticsApi.getContentTypeStats(startDate, endDate),
        analyticsApi.getTimeDistribution(startDate, endDate),
        analyticsApi.getCreatorAnalysis(10, startDate, endDate),
        analyticsApi.getContentLengthAnalysis(startDate, endDate),
      ])

      setDashboardStats(dashboardData as any)
      setEngagementTrends(engagementData as any)
      setTagStats(tagsData as any)
      setContentTypeStats(contentTypesData as any)
      setTimeDistribution(timeDistData as any)
      setCreatorStats(creatorsData as any)
      setContentLengthStats(contentLengthData as any)
    } catch (error: any) {
      message.error(error.message || '加载数据失败')
    } finally {
      setLoading(false)
    }
  }

  const handleDateRangeChange = (dates: any) => {
    if (dates) {
      setDateRange([dates[0].format('YYYY-MM-DD'), dates[1].format('YYYY-MM-DD')])
    } else {
      setDateRange(null)
    }
  }

  // 互动趋势图表配置
  const lineConfig = {
    data: engagementTrends.map((item) => [
      { date: item.date, value: item.likes, type: '点赞' },
      { date: item.date, value: item.collects, type: '收藏' },
      { date: item.date, value: item.comments, type: '评论' },
      { date: item.date, value: item.shares, type: '分享' },
    ]).flat(),
    xField: 'date',
    yField: 'value',
    seriesField: 'type',
    smooth: true,
    height: 300,
  }

  // 标签排行图表配置
  const tagBarConfig = {
    data: tagStats.slice(0, 10).map((item) => ({
      tag: item.tag.length > 10 ? item.tag.slice(0, 10) + '...' : item.tag,
      engagement: item.total_engagement,
    })),
    xField: 'engagement',
    yField: 'tag',
    seriesField: 'tag',
    height: 300,
    legend: false,
  }

  // 内容类型饼图配置
  const pieConfig = {
    data: contentTypeStats.map((item) => ({
      type: item.note_type,
      value: item.count,
    })),
    angleField: 'value',
    colorField: 'type',
    height: 300,
    innerRadius: 0.6,
  }

  // 小时分布柱状图配置
  const hourlyColumnConfig = {
    data: timeDistribution?.hourly || [],
    xField: 'hour',
    yField: 'count',
    height: 250,
    label: {
      position: 'top' as const,
    },
    xAxis: {
      title: { text: '小时' },
    },
    yAxis: {
      title: { text: '笔记数量' },
    },
  }

  // 星期分布柱状图配置
  const weeklyColumnConfig = {
    data: timeDistribution?.weekly || [],
    xField: 'weekday_name',
    yField: 'count',
    height: 250,
    label: {
      position: 'top' as const,
    },
    xAxis: {
      title: { text: '星期' },
    },
    yAxis: {
      title: { text: '笔记数量' },
    },
  }

  // 内容长度图表配置
  const contentLengthConfig = {
    data: contentLengthStats,
    xField: 'length_range',
    yField: 'avg_engagement',
    height: 250,
    label: {
      position: 'top' as const,
    },
    xAxis: {
      title: { text: '内容长度' },
    },
    yAxis: {
      title: { text: '平均互动量' },
    },
  }

  // 创作者表格列配置
  const creatorColumns = [
    {
      title: '排名',
      key: 'rank',
      width: 60,
      render: (_: any, __: any, index: number) => index + 1,
    },
    {
      title: '创作者',
      dataIndex: 'nickname',
      key: 'nickname',
      width: 150,
    },
    {
      title: '笔记数',
      dataIndex: 'note_count',
      key: 'note_count',
      width: 80,
      sorter: (a: CreatorStats, b: CreatorStats) => a.note_count - b.note_count,
    },
    {
      title: '总点赞',
      dataIndex: 'total_likes',
      key: 'total_likes',
      width: 100,
      sorter: (a: CreatorStats, b: CreatorStats) => a.total_likes - b.total_likes,
    },
    {
      title: '总收藏',
      dataIndex: 'total_collects',
      key: 'total_collects',
      width: 100,
      sorter: (a: CreatorStats, b: CreatorStats) => a.total_collects - b.total_collects,
    },
    {
      title: '平均互动',
      dataIndex: 'avg_engagement',
      key: 'avg_engagement',
      width: 100,
      sorter: (a: CreatorStats, b: CreatorStats) => a.avg_engagement - b.avg_engagement,
      render: (value: number) => value.toFixed(1),
    },
    {
      title: 'IP属地',
      dataIndex: 'ip_location',
      key: 'ip_location',
      width: 100,
      render: (value: string) => value || '-',
    },
  ]

  // 标签表格列配置
  const tagColumns = [
    {
      title: '标签',
      dataIndex: 'tag',
      key: 'tag',
      width: 200,
      render: (tag: string) => <Tag color="blue">{tag}</Tag>,
    },
    {
      title: '笔记数',
      dataIndex: 'count',
      key: 'count',
      width: 80,
      sorter: (a: TagStats, b: TagStats) => a.count - b.count,
    },
    {
      title: '平均点赞',
      dataIndex: 'avg_likes',
      key: 'avg_likes',
      width: 100,
      sorter: (a: TagStats, b: TagStats) => a.avg_likes - b.avg_likes,
      render: (value: number) => value.toFixed(1),
    },
    {
      title: '平均收藏',
      dataIndex: 'avg_collects',
      key: 'avg_collects',
      width: 100,
      sorter: (a: TagStats, b: TagStats) => a.avg_collects - b.avg_collects,
      render: (value: number) => value.toFixed(1),
    },
    {
      title: '总互动量',
      dataIndex: 'total_engagement',
      key: 'total_engagement',
      width: 100,
      sorter: (a: TagStats, b: TagStats) => a.total_engagement - b.total_engagement,
    },
  ]

  const tabItems = [
    {
      key: 'engagement',
      label: '互动趋势',
      children: (
        <Card title="互动趋势分析">
          {engagementTrends.length > 0 ? (
            <Line {...lineConfig} />
          ) : (
            <Empty description="暂无数据" />
          )}
        </Card>
      ),
    },
    {
      key: 'tags',
      label: '标签分析',
      children: (
        <Row gutter={16}>
          <Col span={12}>
            <Card title="热门标签排行 (Top 10)">
              {tagStats.length > 0 ? (
                <Bar {...tagBarConfig} />
              ) : (
                <Empty description="暂无数据" />
              )}
            </Card>
          </Col>
          <Col span={12}>
            <Card title="标签详细数据">
              <Table
                columns={tagColumns}
                dataSource={tagStats}
                rowKey="tag"
                pagination={{ pageSize: 10 }}
                size="small"
                scroll={{ y: 300 }}
              />
            </Card>
          </Col>
        </Row>
      ),
    },
    {
      key: 'content',
      label: '内容分析',
      children: (
        <Row gutter={16}>
          <Col span={12}>
            <Card title="内容类型分布">
              {contentTypeStats.length > 0 ? (
                <Pie {...pieConfig} />
              ) : (
                <Empty description="暂无数据" />
              )}
            </Card>
          </Col>
          <Col span={12}>
            <Card title="内容长度与互动关系">
              {contentLengthStats.length > 0 ? (
                <Column {...contentLengthConfig} />
              ) : (
                <Empty description="暂无数据" />
              )}
            </Card>
          </Col>
        </Row>
      ),
    },
    {
      key: 'time',
      label: '时间分析',
      children: (
        <Row gutter={16}>
          <Col span={12}>
            <Card title="发布时间分布 (按小时)">
              {timeDistribution?.hourly ? (
                <Column {...hourlyColumnConfig} />
              ) : (
                <Empty description="暂无数据" />
              )}
            </Card>
          </Col>
          <Col span={12}>
            <Card title="发布时间分布 (按星期)">
              {timeDistribution?.weekly ? (
                <Column {...weeklyColumnConfig} />
              ) : (
                <Empty description="暂无数据" />
              )}
            </Card>
          </Col>
        </Row>
      ),
    },
    {
      key: 'creators',
      label: '创作者排行',
      children: (
        <Card title="高互动创作者排行 (Top 10)">
          <Table
            columns={creatorColumns}
            dataSource={creatorStats}
            rowKey="user_id"
            pagination={false}
            size="small"
          />
        </Card>
      ),
    },
  ]

  return (
    <div>
      <Card style={{ marginBottom: 16 }}>
        <RangePicker
          onChange={handleDateRangeChange}
          style={{ width: 300 }}
          placeholder={['开始日期', '结束日期']}
        />
      </Card>

      <Spin spinning={loading}>
        {dashboardStats && (
          <Row gutter={16} style={{ marginBottom: 16 }}>
            <Col span={4}>
              <Card>
                <Statistic
                  title="总笔记数"
                  value={dashboardStats.total_notes}
                  prefix={<FileTextOutlined />}
                />
              </Card>
            </Col>
            <Col span={4}>
              <Card>
                <Statistic
                  title="总点赞"
                  value={dashboardStats.total_likes}
                  prefix={<LikeOutlined />}
                  valueStyle={{ color: '#ff2442' }}
                />
              </Card>
            </Col>
            <Col span={4}>
              <Card>
                <Statistic
                  title="总收藏"
                  value={dashboardStats.total_collects}
                  prefix={<StarOutlined />}
                  valueStyle={{ color: '#faad14' }}
                />
              </Card>
            </Col>
            <Col span={4}>
              <Card>
                <Statistic
                  title="总评论"
                  value={dashboardStats.total_comments}
                  prefix={<CommentOutlined />}
                  valueStyle={{ color: '#1890ff' }}
                />
              </Card>
            </Col>
            <Col span={4}>
              <Card>
                <Statistic
                  title="平均点赞"
                  value={dashboardStats.avg_likes}
                  precision={1}
                  prefix={<LikeOutlined />}
                />
              </Card>
            </Col>
            <Col span={4}>
              <Card>
                <Statistic
                  title="图文/视频"
                  value={`${dashboardStats.normal_count}/${dashboardStats.video_count}`}
                  prefix={<VideoCameraOutlined />}
                />
              </Card>
            </Col>
          </Row>
        )}

        <Tabs items={tabItems} />
      </Spin>
    </div>
  )
}

export default AnalyticsPage
