import { useState, useEffect } from 'react'
import { Table, Button, Input, Space, Tag, message, Popconfirm, Card, Image, Typography } from 'antd'
import { DeleteOutlined, ExportOutlined, EyeOutlined } from '@ant-design/icons'
import { notesApi, exportApi } from '../services/crawler'
import type { NoteDetail } from '../types/note'

const { Search } = Input
const { Modal } = require('antd')
const { Title, Paragraph, Text } = Typography

function NotesPage() {
  const [loading, setLoading] = useState(false)
  const [notes, setNotes] = useState<any[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(20)
  const [keyword, setKeyword] = useState('')
  const [selectedRowKeys, setSelectedRowKeys] = useState<string[]>([])
  const [detailNote, setDetailNote] = useState<NoteDetail | null>(null)
  const [detailVisible, setDetailVisible] = useState(false)

  useEffect(() => {
    loadNotes()
  }, [page, pageSize])

  const loadNotes = async (searchKeyword?: string) => {
    setLoading(true)
    try {
      const result = await notesApi.listNotes(page, pageSize, searchKeyword || keyword)
      setNotes(result.items || [])
      setTotal(result.total || 0)
    } catch (error: any) {
      message.error(error.message || '加载失败')
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (value: string) => {
    setKeyword(value)
    setPage(1)
    loadNotes(value)
  }

  const handleDelete = async (noteId: string) => {
    try {
      await notesApi.deleteNote(noteId)
      message.success('删除成功')
      loadNotes()
    } catch (error: any) {
      message.error(error.message || '删除失败')
    }
  }

  const handleViewDetail = async (noteId: string) => {
    setLoading(true)
    try {
      const result = await notesApi.getNote(noteId)
      setDetailNote(result)
      setDetailVisible(true)
    } catch (error: any) {
      message.error(error.message || '获取详情失败')
    } finally {
      setLoading(false)
    }
  }

  const handleExport = async () => {
    if (selectedRowKeys.length === 0) {
      message.warning('请选择要导出的笔记')
      return
    }

    setLoading(true)
    try {
      const result = await exportApi.exportNotes(selectedRowKeys, 'excel')
      message.success(`导出成功，共 ${result.count} 条数据`)
      window.open(exportApi.getDownloadUrl(result.filename), '_blank')
    } catch (error: any) {
      message.error(error.message || '导出失败')
    } finally {
      setLoading(false)
    }
  }

  const columns = [
    {
      title: '标题',
      dataIndex: 'title',
      key: 'title',
      ellipsis: true,
      width: 300,
    },
    {
      title: '作者',
      dataIndex: 'user',
      key: 'author',
      width: 120,
      render: (user: any) => user?.nickname || '-',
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
      title: '点赞',
      dataIndex: 'liked_count',
      key: 'likes',
      width: 80,
    },
    {
      title: '收藏',
      dataIndex: 'collected_count',
      key: 'collects',
      width: 80,
    },
    {
      title: '保存时间',
      dataIndex: 'saved_at',
      key: 'saved_at',
      width: 180,
    },
    {
      title: '操作',
      key: 'action',
      width: 180,
      render: (_: any, record: any) => (
        <Space>
          <Button size="small" icon={<EyeOutlined />} onClick={() => handleViewDetail(record.note_id)}>
            查看
          </Button>
          <Popconfirm title="确定删除？" onConfirm={() => handleDelete(record.note_id)}>
            <Button size="small" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <Card style={{ marginBottom: 16 }}>
        <Space>
          <Search
            placeholder="搜索笔记"
            onSearch={handleSearch}
            style={{ width: 300 }}
            allowClear
          />
          <Button type="primary" icon={<ExportOutlined />} onClick={handleExport}>
            导出选中
          </Button>
          <Text>已选择 {selectedRowKeys.length} 条</Text>
        </Space>
      </Card>

      <Table
        columns={columns}
        dataSource={notes}
        rowKey="note_id"
        loading={loading}
        pagination={{
          current: page,
          pageSize,
          total,
          showSizeChanger: true,
          showTotal: (total) => `共 ${total} 条`,
          onChange: (p, ps) => {
            setPage(p)
            setPageSize(ps)
          },
        }}
        rowSelection={{
          selectedRowKeys,
          onChange: (keys) => setSelectedRowKeys(keys as string[]),
        }}
      />

      <Modal
        open={detailVisible}
        title="笔记详情"
        onCancel={() => setDetailVisible(false)}
        footer={null}
        width={800}
      >
        {detailNote && (
          <div>
            <Title level={4}>{detailNote.title}</Title>
            <Space style={{ marginBottom: 16 }}>
              <Tag color="red">{detailNote.note_type === 'video' ? '视频' : '图文'}</Tag>
              <Tag>点赞 {detailNote.liked_count}</Tag>
              <Tag>收藏 {detailNote.collected_count}</Tag>
              <Tag>评论 {detailNote.comment_count}</Tag>
            </Space>
            <Paragraph>
              <Text strong>作者：</Text>
              {detailNote.user.nickname}
            </Paragraph>
            <Paragraph>
              <Text strong>正文：</Text>
              {detailNote.desc}
            </Paragraph>
            {detailNote.tags.length > 0 && (
              <Paragraph>
                <Text strong>标签：</Text>
                {detailNote.tags.map((tag, i) => (
                  <Tag key={i}>{tag}</Tag>
                ))}
              </Paragraph>
            )}
            {detailNote.images.length > 0 && (
              <div style={{ marginTop: 16 }}>
                <Text strong>图片：</Text>
                <div style={{ display: 'flex', gap: 8, marginTop: 8, flexWrap: 'wrap' }}>
                  {detailNote.images.map((img, i) => (
                    <Image key={i} src={img.url} width={150} style={{ borderRadius: 8 }} />
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </Modal>
    </div>
  )
}

export default NotesPage
