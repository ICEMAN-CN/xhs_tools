import { useState } from 'react'
import { Card, Input, Button, message, Space, Typography, Select, Divider, Spin } from 'antd'
import { SendOutlined, CopyOutlined, ReloadOutlined } from '@ant-design/icons'

const { TextArea } = Input
const { Title, Paragraph, Text } = Typography
const { Option } = Select

// AI 内容生成页面（Phase 2 功能）
function GeneratorPage() {
  const [loading, setLoading] = useState(false)
  const [topic, setTopic] = useState('')
  const [style, setStyle] = useState('daily')
  const [generatedContent, setGeneratedContent] = useState({
    title: '',
    content: '',
    tags: [] as string[],
  })

  const handleGenerate = async () => {
    if (!topic.trim()) {
      message.warning('请输入主题或关键词')
      return
    }

    setLoading(true)
    try {
      // TODO: 调用后端 AI 生成 API
      // 目前显示占位内容
      await new Promise((resolve) => setTimeout(resolve, 2000))

      setGeneratedContent({
        title: `【${topic}】超全攻略分享！`,
        content: `姐妹们！今天来分享${topic}的经验～\n\n1️⃣ 首先要说明的是...\n\n2️⃣ 然后要注意...\n\n3️⃣ 最后推荐...\n\n希望对大家有帮助！记得点赞收藏哦～`,
        tags: [topic, '分享', '攻略', '推荐'],
      })
      message.success('生成成功')
    } catch (error: any) {
      message.error(error.message || '生成失败')
    } finally {
      setLoading(false)
    }
  }

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text)
    message.success('已复制到剪贴板')
  }

  return (
    <div>
      <Card title="AI 笔记生成">
        <Space direction="vertical" style={{ width: '100%' }} size="large">
          <div>
            <Text strong>主题/关键词</Text>
            <TextArea
              placeholder="输入笔记主题或关键词，如：护肤心得、美食探店、旅行攻略..."
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              rows={3}
              style={{ marginTop: 8 }}
            />
          </div>

          <div>
            <Text strong>风格选择</Text>
            <Select value={style} onChange={setStyle} style={{ width: 200, marginTop: 8, marginLeft: 16 }}>
              <Option value="daily">日常分享</Option>
              <Option value="tutorial">教程攻略</Option>
              <Option value="review">测评推荐</Option>
              <Option value="vlog">生活记录</Option>
            </Select>
          </div>

          <Button type="primary" icon={<SendOutlined />} onClick={handleGenerate} loading={loading}>
            生成笔记
          </Button>
        </Space>
      </Card>

      {generatedContent.title && (
        <Card title="生成结果" style={{ marginTop: 16 }}>
          <Spin spinning={loading}>
            <Space direction="vertical" style={{ width: '100%' }} size="middle">
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Text strong>标题</Text>
                  <Button
                    size="small"
                    icon={<CopyOutlined />}
                    onClick={() => handleCopy(generatedContent.title)}
                  >
                    复制
                  </Button>
                </div>
                <Title level={4} style={{ marginTop: 8, marginBottom: 0 }}>
                  {generatedContent.title}
                </Title>
              </div>

              <Divider />

              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Text strong>正文</Text>
                  <Button
                    size="small"
                    icon={<CopyOutlined />}
                    onClick={() => handleCopy(generatedContent.content)}
                  >
                    复制
                  </Button>
                </div>
                <Paragraph style={{ marginTop: 8, whiteSpace: 'pre-wrap' }}>
                  {generatedContent.content}
                </Paragraph>
              </div>

              <Divider />

              <div>
                <Text strong>推荐标签</Text>
                <div style={{ marginTop: 8 }}>
                  {generatedContent.tags.map((tag, i) => (
                    <Button key={i} size="small" style={{ marginRight: 8, marginBottom: 8 }}>
                      #{tag}
                    </Button>
                  ))}
                </div>
              </div>
            </Space>
          </Spin>
        </Card>
      )}

      <Card title="功能说明" style={{ marginTop: 16 }}>
        <Paragraph>
          <ul>
            <li>AI 笔记生成功能需要配置 OpenAI API Key 或其他 AI 服务</li>
            <li>支持多种小红书风格：日常分享、教程攻略、测评推荐等</li>
            <li>自动生成符合小红书风格的内容，包含 emoji 和分段</li>
            <li>生成的标签基于小红书热门话题推荐</li>
          </ul>
        </Paragraph>
        <Paragraph type="secondary">
          此功能为 Phase 2 规划功能，目前为演示版本。请在设置页面配置 AI 服务后使用。
        </Paragraph>
      </Card>
    </div>
  )
}

export default GeneratorPage
