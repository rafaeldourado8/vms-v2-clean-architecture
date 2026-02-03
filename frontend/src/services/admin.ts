import api from './api'

export interface CameraDashboard {
  total: number
  online: number
  offline: number
  recording: number
  cameras: Array<{
    id: string
    name: string
    status: 'online' | 'offline'
    fps?: number
    bitrate?: number
    viewers?: number
  }>
}

export interface PluginDashboard {
  total: number
  active: number
  plugins: Array<{
    name: string
    version: string
    status: 'active' | 'inactive' | 'error'
    health: 'healthy' | 'unhealthy'
  }>
}

export interface LPRDashboard {
  total_analyses: number
  analyses_today: number
  unique_plates_today: number
  avg_confidence: number
  recent_analyses: Array<{
    id: string
    plate: string
    camera_name: string
    timestamp: string
    confidence: number
  }>
}

export interface StorageStats {
  total_bytes: number
  used_bytes: number
  free_bytes: number
  usage_percentage: number
  recordings_size: number
  clips_size: number
}

export interface SystemHealth {
  status: 'healthy' | 'degraded' | 'unhealthy'
  services: {
    postgres: boolean
    redis: boolean
    minio: boolean
    mediamtx: boolean
    rabbitmq: boolean
  }
  uptime_seconds: number
}

export const adminService = {
  async getCamerasDashboard(): Promise<CameraDashboard> {
    const { data } = await api.get<CameraDashboard>('/admin/dashboard/cameras')
    return data
  },

  async getPluginsDashboard(): Promise<PluginDashboard> {
    const { data } = await api.get<PluginDashboard>('/admin/dashboard/plugins')
    return data
  },

  async getLPRDashboard(): Promise<LPRDashboard> {
    const { data } = await api.get<LPRDashboard>('/admin/dashboard/lpr')
    return data
  },

  async getStorageStats(): Promise<StorageStats> {
    const { data } = await api.get<StorageStats>('/admin/storage/stats')
    return data
  },

  async getSystemHealth(): Promise<SystemHealth> {
    const { data } = await api.get<SystemHealth>('/health')
    return data
  },

  async getLogs(params?: {
    level?: 'info' | 'warning' | 'error'
    service?: string
    limit?: number
  }): Promise<Array<{
    timestamp: string
    level: string
    service: string
    message: string
  }>> {
    const { data } = await api.get('/admin/logs', { params })
    return data.logs
  },
}
