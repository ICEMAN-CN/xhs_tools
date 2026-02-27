import { useState, useEffect } from 'react'
import { Card, Input, Button, message, Space, Typography, Select, Divider, Spin, Alert, Tag, Modal } from 'antd'
import { SendOutlined, CopyOutlined, TagOutlined, BulbOutlined } from '@ant-design/icons'
import generatorApi from '../services/generator'
import type { AIStatusResponse, ContentType, TitleOptimizeResponse, TagRecommendResponse } from '../types/generator'

const { TextArea } = Input
const { Title, Paragraph, Text } = Typography
const { Option } = Select

function GeneratorPage() {
  const [loading, setLoading] = useState(false)
  const [topic, setTopic] = useState('')
  const [style, setStyle] = useState<ContentType>('daily')
  const [generatedContent, setGeneratedContent] = useState({
    title: '',
    content: '',
    tags: [] as string[],
  })
  const [aiStatus, setAiStatus] = useState<AIStatusResponse | null>(null)
  const [checkingStatus, setCheckingStatus] = useState(true)

  // 标题优化相关
  const [titleModalVisible, setTitleModalVisible] = useState(false)
  const [optimizedTitles, setOptimizedTitles] = useState<string[]>([])
  const [optimizingTitle, setOptimizingTitle] = useState(false)

  // 标签推荐相关
  const [tagModalVisible, setTagModalVisible] = useState(false)
  const [recommendedTags, setRecommendedTags] = useState<string[]>([])
  const [recommendingTags, setRecommendingTags] = useState(false)

  // 检查 AI 服务状态
  useEffect(() => {
    checkAIStatus()
  }, [])

  const checkAIStatus = async (): Promise<void> => {
    setCheckingStatus(true)
    try {
      const status = await generatorApi.getStatus()
      setAiStatus(status)
    } catch {
      // 静默失败，状态检查失败时 UI 会显示未配置提示
    } finally {
      setCheckingStatus(false)
    }
  }

  const handleGenerate = async () => {
    if (!topic.trim()) {
      message.warning('请输入主题或关键词')
      return
    }

    if (!aiStatus?.available) {
      message.error('AI 服务不可用，请检查配置')
      return
    }

    setLoading(true)
    setGeneratedContent({ title: '', content: '', tags: [] })

    let fullContent = ''

    try {
      await generatorApi.generateStream(
        { topic, style },
        (chunk) => {
          fullContent += chunk
          // 实时更新内容
          parseAndSetContent(fullContent)
        },
        () => {
          setLoading(false)
          message.success('生成完成')
        },
        (error) => {
          setLoading(false)
          message.error(`生成失败: ${error}`)
        }
      )
    } catch (error) {
      setLoading(false)
      const errorMessage = error instanceof Error ? error.message : '生成失败'
      message.error(errorMessage)
    }
  }

  const parseAndSetContent = (rawContent: string) => {
    const lines = rawContent.split('\n')
    let title = ''
    let contentLines: string[] = []
    let tags: string[] = []
    let inContent = false
    let inTags = false

    for (const line of lines) {
      const trimmedLine = line.trim()
      if (!trimmedLine) {
        if (inContent) contentLines.push('')
        continue
      }

      // 提取标题
      if (trimmedLine.startsWith('【') && trimmedLine.includes('】') && !title) {
        title = trimmedLine.replace(/【|】/g, '').trim()
        inContent = true
        continue
      }

      // 提取标签
      if (trimmedLine.startsWith('#') || inTags) {
        const tagMatches = trimmedLine.match(/#(\S+)/g)
        if (tagMatches) {
          tags.push(...tagMatches.map(t => t.replace('#', '')))
          inTags = true
          continue
        }
      }

      // 正文内容
      if (inContent || !title) {
        if (!title && trimmedLine.length < 50 && contentLines.length === 0) {
          title = trimmedLine
          inContent = true
        } else {
          contentLines.push(trimmedLine)
          inContent = true
        }
      }
    }

    if (!title) title = '笔记分享'

    const content = contentLines.join('\n\n').trim()
    tags = [...new Set(tags)].slice(0, 10)

    setGeneratedContent({ title, content, tags })
  }

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text)
    message.success('已复制到剪贴板')
  }

  const handleOptimizeTitle = async () => {
    if (!generatedContent.title && !topic) {
      message.warning('请先生成内容或输入主题')
      return
    }

    setOptimizingTitle(true)
    try {
      const result: TitleOptimizeResponse = await generatorApi.optimizeTitle({
        title: generatedContent.title || topic,
      })
      setOptimizedTitles(result.titles)
      setTitleModalVisible(true)
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : '标题优化失败'
      message.error(errorMessage)
    } finally {
      setOptimizingTitle(false)
    }
  }

  const handleRecommendTags = async () => {
    if (!generatedContent.content && !topic) {
      message.warning('请先生成内容或输入主题')
      return
    }

    setRecommendingTags(true)
    try {
      const result: TagRecommendResponse = await generatorApi.recommendTags({
        content: generatedContent.content || topic,
      })
      setRecommendedTags(result.tags)
      setTagModalVisible(true)
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : '标签推荐失败'
      message.error(errorMessage)
    } finally {
      setRecommendingTags(false)
    }
  }

  const handleSelectTitle = (title: string) => {
    setGeneratedContent(prev => ({ ...prev, title }))
    setTitleModalVisible(false)
    message.success('已选择该标题')
  }

  const handleAddTag = (tag: string) => {
    if (!generatedContent.tags.includes(tag)) {
      setGeneratedContent(prev => ({
        ...prev,
        tags: [...prev.tags, tag],
      }))
    }
  }

  const handleRemoveTag = (tagToRemove: string) => {
    setGeneratedContent(prev => ({
      ...prev,
      tags: prev.tags.filter(tag => tag !== tagToRemove),
    }))
  }

  return (
    <div>
      {/* AI 状态提示 */}
      {checkingStatus ? (
        <Alert message="正在检查 AI 服务状态..." type="info" style={{ marginBottom: 16 }} />
      ) : !aiStatus?.configured ? (
        <Alert
          message="AI 服务未配置"
          description="请在设置页面配置 OpenAI API Key 或其他 AI 服务后使用"
          type="warning"
          showIcon
          style={{ marginBottom: 16 }}
        />
      ) : !aiStatus?.available ? (
        <Alert
          message="AI 服务不可用"
          description={`当前提供商: ${aiStatus.provider}, 模型: ${aiStatus.model}。请检查 API Key 是否正确。`}
          type="error"
          showIcon
          style={{ marginBottom: 16 }}
        />
      ) : (
        <Alert
          message={`AI 服务已就绪 - ${aiStatus.provider} / ${aiStatus.model}`}
          type="success"
          showIcon
          style={{ marginBottom: 16 }}
        />
      )}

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

          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={handleGenerate}
            loading={loading}
            disabled={!aiStatus?.available}
          >
            生成笔记
          </Button>
        </Space>
      </Card>

      {generatedContent.title && (
        <Card
          title="生成结果"
          style={{ marginTop: 16 }}
          extra={
            <Space>
              <Button
                size="small"
                icon={<BulbOutlined />}
                onClick={handleOptimizeTitle}
                loading={optimizingTitle}
              >
                优化标题
              </Button>
              <Button
                size="small"
                icon={<TagOutlined />}
                onClick={handleRecommendTags}
                loading={recommendingTags}
              >
                推荐标签
              </Button>
            </Space>
          }
        >
          <Spin spinning={loading} tip="AI 正在生成内容...">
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
                    <Tag
                      key={i}
                      closable
                      onClose={() => handleRemoveTag(tag)}
                      style={{ marginBottom: 8 }}
                    >
                      #{tag}
                    </Tag>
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
            <li>支持多种小红书风格：日常分享、教程攻略、测评推荐、生活记录</li>
            <li>自动生成符合小红书风格的内容，包含 emoji 和分段</li>
            <li>支持标题优化和标签推荐功能</li>
          </ul>
        </Paragraph>
        <Paragraph type="secondary">
          支持的 AI 提供商：OpenAI、智谱 AI（GLM-4）、Ollama 本地模型。请在设置页面配置后使用。
        </Paragraph>
      </Card>

      {/* 标题优化弹窗 */}
      <Modal
        title="优化标题建议"
        open={titleModalVisible}
        onCancel={() => setTitleModalVisible(false)}
        footer={null}
      >
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {optimizedTitles.map((title, index) => (
            <div
              key={index}
              style={{
                padding: '12px 16px',
                background: '#f5f5f5',
                borderRadius: 8,
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
              onClick={() => handleSelectTitle(title)}
              onMouseEnter={(e) => {
                e.currentTarget.style.background = '#e6f7ff'
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.background = '#f5f5f5'
              }}
            >
              {title}
            </div>
          ))}
        </div>
        <Text type="secondary" style={{ display: 'block', marginTop: 16 }}>
          点击选择一个标题使用
        </Text>
      </Modal>

      {/* 标签推荐弹窗 */}
      <Modal
        title="推荐标签"
        open={tagModalVisible}
        onCancel={() => setTagModalVisible(false)}
        footer={null}
      >
        <div style={{ marginBottom: 16 }}>
          <Text type="secondary">点击标签添加到当前笔记</Text>
        </div>
        <div>
          {recommendedTags.map((tag, index) => (
            <Tag
              key={index}
              style={{
                marginBottom: 8,
                cursor: generatedContent.tags.includes(tag) ? 'not-allowed' : 'pointer',
                opacity: generatedContent.tags.includes(tag) ? 0.5 : 1,
              }}
              onClick={() => {
                if (!generatedContent.tags.includes(tag)) {
                  handleAddTag(tag)
                  message.success(`已添加标签: ${tag}`)
                }
              }}
            >
              #{tag}
            </Tag>
          ))}
        </div>
      </Modal>
    </div>
  )
}

export default GeneratorPage
