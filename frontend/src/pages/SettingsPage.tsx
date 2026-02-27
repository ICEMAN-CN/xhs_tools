import { useState } from 'react'
import { Card, Form, Input, Button, Switch, message, Divider, Typography, Space } from 'antd'
import { SaveOutlined } from '@ant-design/icons'

const { Title, Paragraph, Text } = Typography

function SettingsPage() {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)

  const handleSave = async (values: any) => {
    setLoading(true)
    try {
      // TODO: 调用后端保存配置 API
      console.log('Save settings:', values)
      await new Promise((resolve) => setTimeout(resolve, 1000))
      message.success('设置已保存')
    } catch (error: any) {
      message.error(error.message || '保存失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <Card title="基础设置">
        <Form form={form} layout="vertical" onFinish={handleSave}>
          <Form.Item label="小红书 Cookie" name="xhsCookie">
            <Input.Password placeholder="手动设置 Cookie，留空则使用扫码登录" />
          </Form.Item>

          <Form.Item label="代理设置" name="proxyUrl">
            <Input placeholder="代理地址，如 http://127.0.0.1:7890" />
          </Form.Item>

          <Form.Item label="无头模式" name="headless" valuePropName="checked" initialValue={true}>
            <Switch checkedChildren="开" unCheckedChildren="关" />
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit" icon={<SaveOutlined />} loading={loading}>
              保存设置
            </Button>
          </Form.Item>
        </Form>
      </Card>

      <Card title="AI 设置" style={{ marginTop: 16 }}>
        <Form layout="vertical">
          <Form.Item label="OpenAI API Key" name="openaiApiKey">
            <Input.Password placeholder="sk-..." />
          </Form.Item>

          <Form.Item label="API Base URL" name="openaiBaseUrl">
            <Input placeholder="自定义 API 地址，留空使用默认" />
          </Form.Item>

          <Form.Item label="模型选择" name="model">
            <Input defaultValue="gpt-4o-mini" placeholder="gpt-4o-mini" />
          </Form.Item>

          <Form.Item>
            <Button type="primary" icon={<SaveOutlined />} loading={loading}>
              保存 AI 设置
            </Button>
          </Form.Item>
        </Form>
      </Card>

      <Card title="数据管理" style={{ marginTop: 16 }}>
        <Space direction="vertical">
          <div>
            <Text strong>数据目录：</Text>
            <Text code>./data</Text>
          </div>
          <div>
            <Text strong>Cookie 文件：</Text>
            <Text code>./data/cookies.json</Text>
          </div>
          <div>
            <Text strong>导出目录：</Text>
            <Text code>./data/exports</Text>
          </div>
          <Divider />
          <Button danger>清除所有数据</Button>
        </Space>
      </Card>

      <Card title="关于" style={{ marginTop: 16 }}>
        <Space direction="vertical">
          <Title level={5}>XHS Tools v0.1.0</Title>
          <Paragraph type="secondary">
            小红书内容采集、分析、生成工具
          </Paragraph>
          <Paragraph type="warning">
            免责声明：本项目仅供学习交流，严禁用于任何商业和非法用途。
          </Paragraph>
        </Space>
      </Card>
    </div>
  )
}

export default SettingsPage
