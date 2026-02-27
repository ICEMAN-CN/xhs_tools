import { useState } from 'react'
import { Tabs, Card, Input, Button, message, Spin, Image, Tag, Space, Typography, Table, Modal } from 'antd'
import { SearchOutlined, DownloadOutlined, LinkOutlined, UserOutlined } from '@ant-design/icons'
import { crawlerApi, authApi, exportApi } from '../services/crawler'
import type { NoteDetail, NoteListItem } from '../types/note'

const { TextArea } = Input
const { Text, Title, Paragraph } = Typography

function CrawlerPage() {
  const [activeTab, setActiveTab] = useState('search')
  const [loading, setLoading] = useState(false)
  const [searchKeyword, setSearchKeyword] = useState('')
  const [searchResults, setSearchResults] = useState<NoteListItem[]>([])
  const [noteUrl, setNoteUrl] = useState('')
  const [noteDetail, setNoteDetail] = useState<NoteDetail | null>(null)
  const [userId, setUserId] = useState('')
  const [userNotes, setUserNotes] = useState<any[]>([])
  const [qrcodeUrl, setQrcodeUrl] = useState('')
  const [isLoggedIn, setIsLoggedIn] = useState(false)

  // 检查登录状态
  const checkLogin = async () => {
    try {
      const result = await authApi.checkLogin()
      setIsLoggedIn(result.logged_in)
    } catch (error) {
      console.error('检查登录状态失败', error)
    }
  }

  // 获取二维码
  const getQrcode = async () => {
    setLoading(true)
    try {
      const result = await authApi.getQrcode()
      if (result.logged_in) {
        setIsLoggedIn(true)
        message.success('已登录')
      } else if (result.qrcode_url) {
        setQrcodeUrl(result.qrcode_url)
      }
    } catch (error: any) {
      message.error(error.message || '获取二维码失败')
    } finally {
      setLoading(false)
    }
  }

  // 搜索笔记
  const handleSearch = async () => {
    if (!searchKeyword.trim()) {
      message.warning('请输入搜索关键词')
      return
    }

    setLoading(true)
    try {
      const result = await crawlerApi.searchNotes({
        keyword: searchKeyword,
        page: 1,
        page_size: 20,
        sort_type: 'general',
      })
      setSearchResults(result.items || [])
      message.success(`找到 ${result.items?.length || 0} 条结果`)
    } catch (error: any) {
      message.error(error.message || '搜索失败')
    } finally {
      setLoading(false)
    }
  }

  // 采集笔记详情
  const handleCrawlNote = async () => {
    if (!noteUrl.trim()) {
      message.warning('请输入笔记链接或ID')
      return
    }

    setLoading(true)
    try {
      const result = await crawlerApi.crawlNote(noteUrl)
      setNoteDetail(result)
      message.success('采集成功')
    } catch (error: any) {
      message.error(error.message || '采集失败')
    } finally {
      setLoading(false)
    }
  }

  // 采集用户笔记
  const handleCrawlUser = async () => {
    if (!userId.trim()) {
      message.warning('请输入用户ID或主页链接')
      return
    }

    setLoading(true)
    try {
      const result = await crawlerApi.crawlUserNotes(userId)
      setUserNotes(result.notes || [])
      message.success(`找到 ${result.notes?.length || 0} 条笔记`)
    } catch (error: any) {
      message.error(error.message || '采集失败')
    } finally {
      setLoading(false)
    }
  }

  // 下载资源
  const handleDownload = async (noteId: string) => {
    setLoading(true)
    try {
      const result = await crawlerApi.downloadResources(noteId)
      message.success(`下载完成，共 ${result.files?.length || 0} 个文件`)
    } catch (error: any) {
      message.error(error.message || '下载失败')
    } finally {
      setLoading(false)
    }
  }

  // 导出搜索结果
  const handleExport = async () => {
    if (!searchKeyword.trim()) {
      message.warning('请先搜索')
      return
    }

    setLoading(true)
    try {
      const result = await exportApi.exportSearchResults(searchKeyword, 'excel')
      message.success(`导出成功，共 ${result.count} 条数据`)
      // 触发下载
      window.open(exportApi.getDownloadUrl(result.filename), '_blank')
    } catch (error: any) {
      message.error(error.message || '导出失败')
    } finally {
      setLoading(false)
    }
  }

  const searchColumns = [
    {
      title: '封面',
      dataIndex: 'cover',
      key: 'cover',
      width: 100,
      render: (url: string) => <Image src={url} width={80} height={80} style={{ objectFit: 'cover' }} />,
    },
    {
      title: '标题',
      dataIndex: 'title',
      key: 'title',
      ellipsis: true,
    },
    {
      title: '作者',
      dataIndex: 'user',
      key: 'author',
      width: 120,
      render: (user: any) => user?.nickname || '-',
    },
    {
      title: '点赞',
      dataIndex: 'liked_count',
      key: 'likes',
      width: 80,
    },
    {
      title: '类型',
      dataIndex: 'note_type',
      key: 'type',
      width: 80,
      render: (type: string) => (
        <Tag color={type === 'video' ? 'blue' : 'green'}>{type === 'video' ? '视频' : '图文'}</Tag>
      ),
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_: any, record: NoteListItem) => (
        <Space>
          <Button
            size="small"
            onClick={() => {
              setNoteUrl(record.note_id)
              setActiveTab('note')
            }}
          >
            详情
          </Button>
          <Button size="small" icon={<DownloadOutlined />} onClick={() => handleDownload(record.note_id)}>
            下载
          </Button>
        </Space>
      ),
    },
  ]

  return (
    <Spin spinning={loading}>
      <Tabs activeKey={activeTab} onChange={setActiveTab}>
        <Tabs.TabPane tab="搜索采集" key="search">
          <Space.Compact style={{ width: '100%', marginBottom: 16 }}>
            <Input
              placeholder="输入搜索关键词"
              value={searchKeyword}
              onChange={(e) => setSearchKeyword(e.target.value)}
              onPressEnter={handleSearch}
            />
            <Button type="primary" icon={<SearchOutlined />} onClick={handleSearch}>
              搜索
            </Button>
            <Button onClick={handleExport}>导出结果</Button>
          </Space.Compact>

          <Table
            columns={searchColumns}
            dataSource={searchResults}
            rowKey="note_id"
            pagination={{ pageSize: 10 }}
          />
        </Tabs.TabPane>

        <Tabs.TabPane tab="笔记详情" key="note">
          <Space.Compact style={{ width: '100%', marginBottom: 16 }}>
            <Input
              placeholder="输入笔记链接或ID"
              value={noteUrl}
              onChange={(e) => setNoteUrl(e.target.value)}
            />
            <Button type="primary" icon={<LinkOutlined />} onClick={handleCrawlNote}>
              采集
            </Button>
          </Space.Compact>

          {noteDetail && (
            <Card>
              <Title level={4}>{noteDetail.title}</Title>
              <Space style={{ marginBottom: 16 }}>
                <Tag color="red">{noteDetail.note_type === 'video' ? '视频' : '图文'}</Tag>
                <Tag>点赞 {noteDetail.liked_count}</Tag>
                <Tag>收藏 {noteDetail.collected_count}</Tag>
                <Tag>评论 {noteDetail.comment_count}</Tag>
              </Space>
              <Paragraph>
                <Text strong>作者：</Text>
                {noteDetail.user.nickname}
              </Paragraph>
              <Paragraph>
                <Text strong>正文：</Text>
                {noteDetail.desc}
              </Paragraph>
              {noteDetail.tags.length > 0 && (
                <Paragraph>
                  <Text strong>标签：</Text>
                  {noteDetail.tags.map((tag, i) => (
                    <Tag key={i}>{tag}</Tag>
                  ))}
                </Paragraph>
              )}
              {noteDetail.images.length > 0 && (
                <div style={{ marginTop: 16 }}>
                  <Text strong>图片：</Text>
                  <div style={{ display: 'flex', gap: 8, marginTop: 8, flexWrap: 'wrap' }}>
                    {noteDetail.images.map((img, i) => (
                      <Image key={i} src={img.url} width={150} style={{ borderRadius: 8 }} />
                    ))}
                  </div>
                </div>
              )}
              <Button
                type="primary"
                icon={<DownloadOutlined />}
                style={{ marginTop: 16 }}
                onClick={() => handleDownload(noteDetail.note_id)}
              >
                下载资源
              </Button>
            </Card>
          )}
        </Tabs.TabPane>

        <Tabs.TabPane tab="用户采集" key="user">
          <Space.Compact style={{ width: '100%', marginBottom: 16 }}>
            <Input
              placeholder="输入用户ID或主页链接"
              value={userId}
              onChange={(e) => setUserId(e.target.value)}
            />
            <Button type="primary" icon={<UserOutlined />} onClick={handleCrawlUser}>
              采集
            </Button>
          </Space.Compact>

          <Table
            columns={[
              { title: '标题', dataIndex: 'title', key: 'title' },
              { title: '点赞', dataIndex: 'likes', key: 'likes', width: 80 },
              {
                title: '操作',
                key: 'action',
                width: 150,
                render: (_: any, record: any) => (
                  <Space>
                    <Button
                      size="small"
                      onClick={() => {
                        setNoteUrl(record.note_id)
                        setActiveTab('note')
                      }}
                    >
                      详情
                    </Button>
                    <Button size="small" onClick={() => handleDownload(record.note_id)}>
                      下载
                    </Button>
                  </Space>
                ),
              },
            ]}
            dataSource={userNotes}
            rowKey="note_id"
            pagination={{ pageSize: 10 }}
          />
        </Tabs.TabPane>

        <Tabs.TabPane tab="登录管理" key="login">
          <Card>
            <Space direction="vertical" style={{ width: '100%' }}>
              <Button type="primary" onClick={getQrcode}>
                获取登录二维码
              </Button>
              {qrcodeUrl && (
                <div>
                  <img src={qrcodeUrl} alt="登录二维码" style={{ width: 200 }} />
                  <p>请使用小红书 App 扫描二维码登录</p>
                </div>
              )}
              <Button onClick={checkLogin}>检查登录状态</Button>
              {isLoggedIn && <Tag color="green">已登录</Tag>}
            </Space>
          </Card>
        </Tabs.TabPane>
      </Tabs>
    </Spin>
  )
}

export default CrawlerPage
