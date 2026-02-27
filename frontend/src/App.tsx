import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Layout, Menu } from 'antd'
import {
  SearchOutlined,
  FileTextOutlined,
  SettingOutlined,
  RobotOutlined,
  BarChartOutlined,
} from '@ant-design/icons'
import CrawlerPage from './pages/CrawlerPage'
import NotesPage from './pages/NotesPage'
import GeneratorPage from './pages/GeneratorPage'
import SettingsPage from './pages/SettingsPage'
import AnalyticsPage from './pages/AnalyticsPage'

const { Sider, Content, Header } = Layout

const menuItems = [
  { key: '/crawler', icon: <SearchOutlined />, label: '数据采集' },
  { key: '/notes', icon: <FileTextOutlined />, label: '笔记管理' },
  { key: '/analytics', icon: <BarChartOutlined />, label: '数据分析' },
  { key: '/generator', icon: <RobotOutlined />, label: 'AI生成' },
  { key: '/settings', icon: <SettingOutlined />, label: '设置' },
]

function App() {
  return (
    <BrowserRouter>
      <Layout style={{ minHeight: '100vh' }}>
        <Sider width={220} theme="light">
          <div
            style={{
              height: 64,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              borderBottom: '1px solid #f0f0f0',
            }}
          >
            <h2 style={{ margin: 0, color: '#ff2442' }}>XHS Tools</h2>
          </div>
          <Menu
            mode="inline"
            defaultSelectedKeys={['/crawler']}
            items={menuItems}
            onClick={({ key }) => {
              window.location.href = key
            }}
          />
        </Sider>
        <Layout>
          <Header
            style={{
              padding: '0 24px',
              background: '#fff',
              borderBottom: '1px solid #f0f0f0',
            }}
          >
            <h1 style={{ margin: 0, fontSize: 18 }}>小红书工具</h1>
          </Header>
          <Content style={{ margin: 24, background: '#fff', padding: 24, borderRadius: 8 }}>
            <Routes>
              <Route path="/" element={<Navigate to="/crawler" replace />} />
              <Route path="/crawler" element={<CrawlerPage />} />
              <Route path="/notes" element={<NotesPage />} />
              <Route path="/analytics" element={<AnalyticsPage />} />
              <Route path="/generator" element={<GeneratorPage />} />
              <Route path="/settings" element={<SettingsPage />} />
            </Routes>
          </Content>
        </Layout>
      </Layout>
    </BrowserRouter>
  )
}

export default App
