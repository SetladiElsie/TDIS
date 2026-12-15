import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { forgotPassword } from '../services/authService';
import '../styles/Auth.css';

const ForgotPassword = () => {
  const [email, setEmail] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setLoading(true);

    try {
      const response = await forgotPassword(email);
      setMessage(response.message);
      setSubmitted(true);
      console.log('Password reset email sent:', response);
    } catch (err) {
      console.error('Password reset failed:', err);
      setError(
        err.response?.data?.error || 'Failed to send password reset email. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  if (submitted) {
    return (
      <div className="auth-container">
        <div className="auth-card">
          <div className="auth-header">
            <div className="brand-mark">T</div>
            <h1 className="auth-title">Check Your Email</h1>
            <p className="auth-subtitle">Password reset link sent</p>
          </div>

          <div className="auth-form">
            <div className="alert alert-success">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" style={{ marginRight: '10px' }}>
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                <polyline points="22 4 12 14.01 9 11.01"></polyline>
              </svg>
              {message}
            </div>

            <div style={{ marginTop: '20px', padding: '15px', background: '#f9f9f9', borderRadius: '8px' }}>
              <p style={{ margin: 0, fontSize: '14px', color: '#666' }}>
                <strong>What's next?</strong>
              </p>
              <ul style={{ marginTop: '10px', paddingLeft: '20px', fontSize: '14px', color: '#666' }}>
                <li>Check your email inbox for {email}</li>
                <li>Click the password reset link in the email</li>
                <li>Create a new password</li>
                <li>Log in with your new password</li>
              </ul>
              <p style={{ marginTop: '15px', fontSize: '12px', color: '#999' }}>
                <strong>Note:</strong> The reset link will expire in 1 hour for security reasons.
              </p>
            </div>
          </div>

          <div className="auth-footer">
            <p className="text-muted">
              Didn't receive the email?{' '}
              <button 
                onClick={() => setSubmitted(false)} 
                className="auth-link"
                style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#764ba2', textDecoration: 'underline' }}
              >
                Try again
              </button>
            </p>
            <p className="text-muted">
              <Link to="/login" className="auth-link">
                Back to login
              </Link>
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <div className="brand-mark">T</div>
          <h1 className="auth-title">Forgot Password?</h1>
          <p className="auth-subtitle">Enter your email to reset your password</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          {error && (
            <div className="alert alert-danger">
              {error}
            </div>
          )}

          {message && (
            <div className="alert alert-success">
              {message}
            </div>
          )}

          <div className="form-group">
            <label htmlFor="email">Email Address</label>
            <input
              type="email"
              id="email"
              className="form-control"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
              autoComplete="email"
              autoFocus
            />
            <small className="form-text text-muted">
              We'll send you a password reset link to this email address
            </small>
          </div>

          <button
            type="submit"
            className="btn btn-primary btn-block"
            disabled={loading}
          >
            {loading ? 'Sending...' : 'Send Reset Link'}
          </button>
        </form>

        <div className="auth-footer">
          <p className="text-muted">
            Remember your password?{' '}
            <Link to="/login" className="auth-link">
              Back to login
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default ForgotPassword;
