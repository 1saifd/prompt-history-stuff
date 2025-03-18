import React, { useState } from 'react';
import axios from 'axios';

const SignIn = ({ setAuth, setView }) => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);
        
        if (!username || !password) {
            setError('Username and password are required');
            setLoading(false);
            return;
        }
        
        try {
            const response = await axios.post('http://localhost:5001/signin', 
                { username, password },
                { 
                    headers: { 
                        'Content-Type': 'application/json'
                    },
                    withCredentials: true
                }
            );
            
            if (response.data && response.data.access_token) {
                localStorage.setItem('token', response.data.access_token);
                setAuth(true);
            } else {
                setError('Invalid response from server');
            }
        } catch (err) {
            console.error('Login error:', err);
            setError(err.response?.data?.error || 'Invalid credentials. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <h2>Sign In to Proof Of Concept Generator</h2>
            <form onSubmit={handleSubmit}>
                <input
                    type="text"
                    placeholder="Username"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    required
                />
                <input
                    type="password"
                    placeholder="Password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                />
                <button type="submit" disabled={loading}>
                    {loading ? (
                        <div className="button-content">
                            <div className="spinner"></div>
                            <span>Signing In...</span>
                        </div>
                    ) : (
                        'Sign In'
                    )}
                </button>
            </form>
            {error && <div className="auth-error">{error}</div>}
            
            <div className="auth-switch">
                Don't have an account? 
                <button 
                    className="register-button" 
                    onClick={() => setView('signup')}
                >
                    Sign Up
                </button>
            </div>
        </div>
    );
};

export default SignIn;