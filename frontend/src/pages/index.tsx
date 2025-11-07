import { useState, useEffect } from 'react';
import Head from 'next/head';
import { apiService, LoginCredentials, LocationCoordinates, CheckInRequest } from '@/services/api';

export default function Home() {
  // Authentication state
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  // Location state
  const [latitude, setLatitude] = useState('3.1390');
  const [longitude, setLongitude] = useState('101.6869');

  // UI state
  const [loading, setLoading] = useState(false);
  const [quickLoading, setQuickLoading] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const [lastAction, setLastAction] = useState<string | null>(null);
  const [quickApiKey, setQuickApiKey] = useState('');
  const [rememberApiKey, setRememberApiKey] = useState(false);

  // Load initial status
  useEffect(() => {
    loadStatus();
  }, []);

  // Load stored API key on first render
  useEffect(() => {
    if (typeof window === 'undefined') return;
    const savedKey = window.localStorage.getItem('quickApiKey');
    if (savedKey) {
      setQuickApiKey(savedKey);
      setRememberApiKey(true);
    }
  }, []);

  const loadStatus = async () => {
    try {
      const status = await apiService.getStatus();
      const authState =
        Boolean(status.authentication?.logged_in) ||
        Boolean(status.authentication?.authenticated);
      setIsAuthenticated(authState);

      const locationSource =
        status.authentication?.current_location || status.fixed_location;

      if (locationSource?.latitude !== undefined) {
        setLatitude(locationSource.latitude.toString());
      }
      if (locationSource?.longitude !== undefined) {
        setLongitude(locationSource.longitude.toString());
      }
    } catch (error) {
      console.error('Failed to load status:', error);
    }
  };

  const showMessage = (type: 'success' | 'error', text: string) => {
    setMessage({ type, text });
    setTimeout(() => setMessage(null), 5000);
  };

  const handleQuickKeyChange = (value: string) => {
    setQuickApiKey(value);
    if (rememberApiKey && typeof window !== 'undefined') {
      window.localStorage.setItem('quickApiKey', value);
    }
  };

  const handleRememberKeyToggle = (checked: boolean) => {
    setRememberApiKey(checked);
    if (typeof window === 'undefined') {
      return;
    }
    if (checked) {
      window.localStorage.setItem('quickApiKey', quickApiKey);
    } else {
      window.localStorage.removeItem('quickApiKey');
    }
  };

  const handleQuickCheckIn = async () => {
    if (!quickApiKey.trim()) {
      showMessage('error', 'API key is required for quick check-in');
      return;
    }

    setQuickLoading(true);

    try {
      const parsedLat = parseFloat(latitude);
      const parsedLon = parseFloat(longitude);
      const hasValidCoordinates = !Number.isNaN(parsedLat) && !Number.isNaN(parsedLon);
      const payload: CheckInRequest | undefined = hasValidCoordinates
        ? { latitude: parsedLat, longitude: parsedLon }
        : undefined;

      const result = await apiService.quickCheckIn(quickApiKey.trim(), payload);
      setLastAction(`Quick check-in at ${new Date().toLocaleTimeString()}`);
      showMessage(
        'success',
        `Quick check-in successful at ${result.location?.latitude}, ${result.location?.longitude}`
      );
    } catch (error: any) {
      showMessage('error', error.message || 'Quick check-in failed');
    } finally {
      setQuickLoading(false);
    }
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const credentials: LoginCredentials = { email, password };
      await apiService.login(credentials);
      setIsAuthenticated(true);
      showMessage('success', 'Login successful!');
      setPassword(''); // Clear password for security
    } catch (error: any) {
      showMessage('error', error.message || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  const handleCheckIn = async () => {
    setLoading(true);

    try {
      const result = await apiService.checkIn();
      setLastAction(`Checked in at ${new Date().toLocaleTimeString()}`);
      showMessage('success', `Check-in successful at ${result.location?.latitude}, ${result.location?.longitude}`);
    } catch (error: any) {
      showMessage('error', error.message || 'Check-in failed');
    } finally {
      setLoading(false);
    }
  };

  const handleCheckOut = async () => {
    setLoading(true);

    try {
      const result = await apiService.checkOut();
      setLastAction(`Checked out at ${new Date().toLocaleTimeString()}`);
      showMessage('success', `Check-out successful at ${result.location?.latitude}, ${result.location?.longitude}`);
    } catch (error: any) {
      showMessage('error', error.message || 'Check-out failed');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateLocation = async () => {
    setLoading(true);

    try {
      const location: LocationCoordinates = {
        latitude: parseFloat(latitude),
        longitude: parseFloat(longitude)
      };
      await apiService.updateLocation(location);
      showMessage('success', 'Location updated successfully!');
    } catch (error: any) {
      showMessage('error', error.message || 'Failed to update location');
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Head>
        <title>Vimigo Check-in Tool</title>
        <meta name="description" content="Automated Vimigo check-in with location spoofing" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <div className="container">
        <div className="card">
          <h1 className="title">Vimigo Check-in</h1>
          <p className="subtitle">Automated attendance with fixed location</p>

          <div className="quick-card">
            <h2 className="section-title">One-tap Check-in</h2>
            <p className="section-subtitle">
              Trigger the headless automation hosted on your server from any device.
            </p>

            <div className="form-group">
              <label className="label" htmlFor="api-key">
                API Key
              </label>
              <input
                id="api-key"
                type="password"
                className="input"
                value={quickApiKey}
                onChange={(e) => handleQuickKeyChange(e.target.value)}
                placeholder="Paste your AUTOMATION_API_KEY value"
                disabled={quickLoading}
              />
            </div>

            <label className="remember-toggle">
              <input
                type="checkbox"
                checked={rememberApiKey}
                onChange={(e) => handleRememberKeyToggle(e.target.checked)}
                disabled={quickLoading}
              />
              <span>Remember this key on this device</span>
            </label>

            <button
              onClick={handleQuickCheckIn}
              className="button button-success"
              disabled={quickLoading}
            >
              {quickLoading ? 'Checking in...' : 'Run Quick Check-in'}
            </button>

            <p className="hint">
              Backend must define <code>AUTOMATION_API_KEY</code>, <code>VIMIGO_EMAIL</code> and{' '}
              <code>VIMIGO_PASSWORD</code>. Requests run fully headless.
            </p>
          </div>

          <div className="divider thick"></div>

          {message && (
            <div className={`alert ${message.type === 'success' ? 'alert-success' : 'alert-error'}`}>
              {message.text}
            </div>
          )}

          {!isAuthenticated ? (
            <form onSubmit={handleLogin}>
              <div className="form-group">
                <label className="label" htmlFor="email">
                  Email Address
                </label>
                <input
                  id="email"
                  type="email"
                  className="input"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Enter your Vimigo email"
                  required
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label" htmlFor="password">
                  Password
                </label>
                <input
                  id="password"
                  type="password"
                  className="input"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  required
                  disabled={loading}
                />
              </div>

              <button
                type="submit"
                className="button button-primary"
                disabled={loading}
              >
                {loading ? 'Logging in...' : 'Login to Vimigo'}
              </button>
            </form>
          ) : (
            <>
              <div className="status-card">
                <h3 style={{ marginBottom: '1rem', color: '#2d3748' }}>Status</h3>
                <div className="status-item">
                  <span className="status-label">Authentication:</span>
                  <span className="status-value" style={{ color: '#48bb78' }}>Authenticated ✓</span>
                </div>
                {lastAction && (
                  <div className="status-item">
                    <span className="status-label">Last Action:</span>
                    <span className="status-value">{lastAction}</span>
                  </div>
                )}
              </div>

              <div className="divider"></div>

              <h3 style={{ marginBottom: '1rem', color: '#2d3748' }}>Fixed Location</h3>
              <div className="location-grid">
                <div className="form-group">
                  <label className="label" htmlFor="latitude">
                    Latitude
                  </label>
                  <input
                    id="latitude"
                    type="number"
                    step="any"
                    className="input"
                    value={latitude}
                    onChange={(e) => setLatitude(e.target.value)}
                    disabled={loading}
                  />
                </div>

                <div className="form-group">
                  <label className="label" htmlFor="longitude">
                    Longitude
                  </label>
                  <input
                    id="longitude"
                    type="number"
                    step="any"
                    className="input"
                    value={longitude}
                    onChange={(e) => setLongitude(e.target.value)}
                    disabled={loading}
                  />
                </div>
              </div>

              <button
                onClick={handleUpdateLocation}
                className="button button-primary"
                disabled={loading}
              >
                {loading ? 'Updating...' : 'Update Location'}
              </button>

              <div className="divider"></div>

              <h3 style={{ marginBottom: '1rem', color: '#2d3748' }}>Actions</h3>
              <button
                onClick={handleCheckIn}
                className="button button-success"
                disabled={loading}
              >
                {loading ? 'Processing...' : 'Check In'}
              </button>

              <button
                onClick={handleCheckOut}
                className="button button-danger"
                disabled={loading}
              >
                {loading ? 'Processing...' : 'Check Out'}
              </button>

              <p style={{ textAlign: 'center', color: '#718096', fontSize: '0.875rem', marginTop: '1rem' }}>
                All check-ins will use the fixed location above
              </p>
            </>
          )}
        </div>

        <p style={{ color: 'white', marginTop: '2rem', textAlign: 'center', fontSize: '0.875rem' }}>
          Vimigo Check-in Tool v1.0 | For personal use only
        </p>
      </div>
    </>
  );
}
