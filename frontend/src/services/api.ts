/**
 * API service for communicating with the Vimigo check-in backend
 */
import axios, { AxiosInstance } from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface LoginCredentials {
  email: string;
  password: string;
}

interface LocationCoordinates {
  latitude: number;
  longitude: number;
}

interface CheckInRequest {
  latitude?: number;
  longitude?: number;
}

interface ApiResponse {
  success: boolean;
  message: string;
  timestamp?: string;
  data?: any;
  location?: LocationCoordinates;
}

class VimigoApiService {
  private client: AxiosInstance;

  private formatError(error: any, fallback: string): string {
    if (error?.response?.data?.detail) {
      return error.response.data.detail;
    }

    if (axios.isAxiosError(error)) {
      if (error.code === 'ERR_NETWORK') {
        return `${fallback}: network request failed (check NEXT_PUBLIC_API_URL and CORS)`;
      }
      if (error.response) {
        return `${fallback}: HTTP ${error.response.status}`;
      }
    }

    if (error?.message) {
      return `${fallback}: ${error.message}`;
    }

    return fallback;
  }

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 30000,
    });
  }

  /**
   * Login to Vimigo
   */
  async login(credentials: LoginCredentials): Promise<ApiResponse> {
    try {
      const response = await this.client.post('/api/login', credentials);
      return response.data;
    } catch (error: any) {
      throw new Error(this.formatError(error, 'Login failed'));
    }
  }

  /**
   * Perform check-in with optional custom location
   */
  async checkIn(location?: CheckInRequest): Promise<ApiResponse> {
    try {
      const response = await this.client.post('/api/checkin', location || {});
      return response.data;
    } catch (error: any) {
      throw new Error(this.formatError(error, 'Check-in failed'));
    }
  }

  /**
   * Perform check-out with optional custom location
   */
  async checkOut(location?: CheckInRequest): Promise<ApiResponse> {
    try {
      const response = await this.client.post('/api/checkout', location || {});
      return response.data;
    } catch (error: any) {
      throw new Error(this.formatError(error, 'Check-out failed'));
    }
  }

  /**
   * Trigger the API-key protected quick check-in endpoint
   */
  async quickCheckIn(apiKey: string, location?: CheckInRequest): Promise<ApiResponse> {
    if (!apiKey) {
      throw new Error('API key is required');
    }

    try {
      const response = await this.client.post('/api/quick-checkin', location ?? {}, {
        headers: {
          'x-api-key': apiKey,
        },
      });
      return response.data;
    } catch (error: any) {
      throw new Error(this.formatError(error, 'Quick check-in failed'));
    }
  }

  /**
   * Get current status
   */
  async getStatus(): Promise<any> {
    try {
      const response = await this.client.get('/api/status');
      return response.data;
    } catch (error: any) {
      throw new Error(this.formatError(error, 'Failed to get status'));
    }
  }

  /**
   * Get current fixed location
   */
  async getLocation(): Promise<LocationCoordinates> {
    try {
      const response = await this.client.get('/api/location');
      return response.data.location;
    } catch (error: any) {
      throw new Error(this.formatError(error, 'Failed to get location'));
    }
  }

  /**
   * Update fixed location
   */
  async updateLocation(location: LocationCoordinates): Promise<ApiResponse> {
    try {
      const response = await this.client.put('/api/location', location);
      return response.data;
    } catch (error: any) {
      throw new Error(this.formatError(error, 'Failed to update location'));
    }
  }
}

export const apiService = new VimigoApiService();
export type { LoginCredentials, LocationCoordinates, CheckInRequest, ApiResponse };
