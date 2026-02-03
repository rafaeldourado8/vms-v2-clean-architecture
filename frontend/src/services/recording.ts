import api from './api'

export interface Recording {
  id: string
  camera_id: string
  start_time: string
  end_time: string
  file_path: string
  size_bytes: number
  duration_seconds: number
  status: 'recording' | 'completed' | 'failed'
}

export interface TimelineSegment {
  start: string
  end: string
  type: 'continuous' | 'motion' | 'event'
  has_recording: boolean
}

export interface PlaybackURL {
  url: string
  expires_at: string
}

export const recordingService = {
  async searchRecordings(params: {
    camera_id: string
    start_time: string
    end_time: string
  }): Promise<Recording[]> {
    const { data } = await api.get<{ recordings: Recording[] }>('/recordings', { params })
    return data.recordings
  },

  async getTimeline(cameraId: string, date: string): Promise<TimelineSegment[]> {
    const { data } = await api.get<{ segments: TimelineSegment[] }>(
      `/recordings/timeline`,
      { params: { camera_id: cameraId, date } }
    )
    return data.segments
  },

  async getPlaybackURL(recordingId: string): Promise<PlaybackURL> {
    const { data } = await api.get<PlaybackURL>(`/recordings/${recordingId}/playback`)
    return data
  },

  async startRecording(cameraId: string): Promise<void> {
    await api.post(`/recordings/${cameraId}/start`)
  },

  async stopRecording(cameraId: string): Promise<void> {
    await api.post(`/recordings/${cameraId}/stop`)
  },

  async deleteRecording(recordingId: string): Promise<void> {
    await api.delete(`/recordings/${recordingId}`)
  },
}
