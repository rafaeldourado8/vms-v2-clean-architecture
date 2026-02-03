import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/store/authStore'
import type {
  AuthResponse,
  Camera,
  CameraCreateRequest,
  Clip,
  ClipCreateRequest,
  DashboardStats,
  Detection,
  LoginRequest,
  Mosaico,
  MosaicoCreateRequest,
  PaginatedResponse,
  User,
} from '@/types'

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = useAuthStore.getState().accessToken
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const authService = {
  async login(credentials: LoginRequest): Promise<AuthResponse> {
    const { data } = await api.post<{access_token: string, token_type: string}>('/auth/login', credentials)
    return { access: data.access_token, user: { id: 1, email: credentials.username, name: 'Admin', role: 'admin', is_active: true, created_at: new Date().toISOString() } }
  },

  async logout(): Promise<void> {
    // No logout endpoint
  },

  async getMe(): Promise<User> {
    return { id: 1, email: 'admin', name: 'Admin', role: 'admin', is_active: true, created_at: new Date().toISOString() }
  },
}

export const cameraService = {
  async list(): Promise<Camera[]> {
    const { data } = await api.get<{cameras: any[]}>('/admin/cameras')
    return data.cameras.map(c => ({
      id: c.id,
      name: c.name,
      location: c.location,
      status: c.status,
      stream_url: c.rtsp_url,
      thumbnail_url: null,
      snapshot_url: null,
      latitude: null,
      longitude: null,
      detection_settings: {},
      roi_areas: [],
      virtual_lines: [],
      tripwires: [],
      zone_triggers: [],
      recording_enabled: c.recording,
      recording_retention_days: 30,
      ai_enabled: c.lpr_enabled,
      created_at: c.created_at,
      stream_url_frontend: `/api/stream/${c.id}/index.m3u8`,
      ai_websocket_url: ''
    }))
  },

  async get(id: string): Promise<Camera> {
    const cameras = await this.list()
    const camera = cameras.find(c => c.id === id)
    if (!camera) throw new Error('Camera not found')
    return camera
  },

  async create(camera: CameraCreateRequest): Promise<Camera> {
    const { data } = await api.post('/admin/cameras', {
      name: camera.name,
      rtsp_url: camera.stream_url,
      location: camera.location,
      recording: false,
      lpr_enabled: false
    })
    return {
      id: data.id,
      name: data.name,
      location: data.location,
      status: data.status,
      stream_url: data.rtsp_url,
      thumbnail_url: null,
      snapshot_url: null,
      latitude: null,
      longitude: null,
      detection_settings: {},
      roi_areas: [],
      virtual_lines: [],
      tripwires: [],
      zone_triggers: [],
      recording_enabled: data.recording,
      recording_retention_days: 30,
      ai_enabled: data.lpr_enabled,
      created_at: data.created_at,
      stream_url_frontend: `/api/stream/${data.id}/index.m3u8`,
      ai_websocket_url: ''
    }
  },

  async update(id: string, camera: Partial<CameraCreateRequest>): Promise<Camera> {
    await api.put(`/admin/cameras/${id}`, {
      name: camera.name,
      rtsp_url: camera.stream_url,
      location: camera.location
    })
    return this.get(id)
  },

  async delete(id: string): Promise<void> {
    await api.delete(`/admin/cameras/${id}`)
  },

  async updateDetectionConfig(id: string, config: any): Promise<void> {
    // Not implemented
  },

  async toggleAI(id: string, enabled: boolean): Promise<void> {
    await api.put(`/admin/cameras/${id}`, { lpr_enabled: enabled })
  },
}

export const detectionService = {
  async list(params?: any): Promise<PaginatedResponse<Detection>> {
    const { data } = await api.get<{analyses: any[]}>('/admin/lpr', { params })
    return {
      count: data.analyses.length,
      next: null,
      previous: null,
      results: data.analyses.map(a => ({
        id: a.id,
        camera_id: a.camera_id,
        camera_name: a.camera_name,
        plate: a.plate,
        confidence: a.confidence,
        timestamp: a.timestamp,
        vehicle_type: 'unknown' as const,
        image_url: a.image_path,
        video_url: null
      }))
    }
  },

  async get(id: number): Promise<Detection> {
    const list = await this.list()
    const detection = list.results.find(d => d.id === id)
    if (!detection) throw new Error('Detection not found')
    return detection
  },
}

export const dashboardService = {
  async getStats(): Promise<DashboardStats> {
    return {
      total_cameras: 0,
      cameras_status: { online: 0, offline: 0 },
      detections_24h: 0,
      detections_by_type: {},
      recent_activity: [],
      cached: false
    }
  },
}

export const streamingService = {
  async getStats() {
    return { active_streams: 0, total_viewers: 0, streams: [] }
  },

  async provisionCamera(cameraId: string, rtspUrl: string, name: string) {
    return { success: true }
  },

  async getCameraStatus(cameraId: string) {
    return { status: 'ready' }
  },

  getHlsUrl(cameraId: string): string {
    return `/api/stream/${cameraId}/index.m3u8`
  },
}

export const aiService = {
  async getStatus(cameraId: string) {
    return { status: 'idle' }
  },

  async startProcessing(cameraId: string) {
    return { success: true }
  },

  async stopProcessing(cameraId: string) {
    return { success: true }
  },

  async testDetection(cameraId: string) {
    return { success: true }
  },
}

export const clipService = {
  async list(): Promise<Clip[]> {
    return []
  },

  async create(clip: ClipCreateRequest): Promise<Clip> {
    throw new Error('Not implemented')
  },

  async delete(id: number): Promise<void> {
    // Not implemented
  },
}

export const mosaicoService = {
  async list(): Promise<Mosaico[]> {
    return []
  },

  async create(mosaico: MosaicoCreateRequest): Promise<Mosaico> {
    throw new Error('Not implemented')
  },

  async updateCameras(id: number, cameras: any[]): Promise<Mosaico> {
    throw new Error('Not implemented')
  },

  async delete(id: number): Promise<void> {
    // Not implemented
  },
}

export default api