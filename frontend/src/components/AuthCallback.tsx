import React, { useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';

const AuthCallback: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  useEffect(() => {
    const code = searchParams.get('code');
    const state = searchParams.get('state');
    const error = searchParams.get('error');

    if (error) {
      console.error('OAuth 인증 실패:', error);
      navigate('/trends?auth=error');
      return;
    }

    if (code && state) {
      handleAuthCallback(code, state);
    }
  }, [searchParams, navigate]);

  const handleAuthCallback = async (code: string, state: string) => {
    try {
      const response = await fetch(`${process.env.REACT_APP_API_URL}/api/google/auth/callback?code=${code}&state=${state}`);

      if (response.ok) {
        navigate('/trends?auth=success');
      } else {
        throw new Error('인증 처리 실패');
      }
    } catch (error) {
      console.error('인증 콜백 처리 중 오류:', error);
      navigate('/trends?auth=error');
    }
  };

  return (
    <div className="confluence-card" style={{ textAlign: 'center', padding: '64px 32px' }}>
      <div style={{ marginBottom: '24px' }}>
        <div className="loading-spinner" style={{
          width: '48px',
          height: '48px',
          border: '4px solid #f3f3f3',
          borderTop: '4px solid #0052CC',
          borderRadius: '50%',
          animation: 'spin 1s linear infinite',
          margin: '0 auto'
        }} />
      </div>
      <h2 style={{ fontSize: '20px', fontWeight: '600', marginBottom: '8px', color: '#172B4D' }}>
        Google 인증 처리 중...
      </h2>
      <p style={{ color: '#8993A4' }}>
        잠시만 기다려주세요
      </p>

      <style>
        {`
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
        `}
      </style>
    </div>
  );
};

export default AuthCallback;