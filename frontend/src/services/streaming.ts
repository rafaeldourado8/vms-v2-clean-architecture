import api from './api'

export interface StreamURLs {
  hls: string
  webrtc: string
  rtsp: string
}

export interface StreamStatus {
  camera_id: string
  status: 'active' | 'inactive' | 'error'
  viewers: number
  bitrate?: number
  fps?: number
}

export const streamingService = {
  async startStream(cameraId: string): Promise<void> {
    await api.post(`/streaming/${cameraId}/start`)
  },

  async stopStream(cameraId: string): Promise<void> {
    await api.post(`/streaming/${cameraId}/stop`)
  },

  async getStreamURLs(cameraId: string): Promise<StreamURLs> {
    const { data } = await api.get<StreamURLs>(`/streaming/${cameraId}/urls`)
    return data
  },

  async getStreamStatus(cameraId: string): Promise<StreamStatus> {
    const { data } = await api.get<StreamStatus>(`/streaming/${cameraId}/status`)
    return data
  },

  getHLSUrl(cameraId: string): string {
    return `/api/streaming/${cameraId}/hls/index.m3u8`
  },

  getWebRTCUrl(cameraId: string): string {
    return `/api/streaming/${cameraId}/webrtc`
  },
}
