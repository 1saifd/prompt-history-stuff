import React, { useState } from 'react';
import axios from 'axios';

const SignUp = ({ setView }) => {
    const [formData, setFormData] = useState({
        first_name: '',
        last_name: '',
        email: '',
        username: '',
        password: '',
        confirm_password: ''
    });
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');
    const [loading, setLoading] = useState(false);

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setSuccess('');
        
        // Validate passwords match
        if (formData.password !== formData.confirm_password) {
            setError('Passwords do not match');
            return;
        }
        
        // Validate required fields
        for (const [key, value] of Object.entries(formData)) {
            if (key !== 'confirm_password' && !value) {
                setError(`${key.replace('_', ' ')} is required`);
                return;
            }
        }
        
        setLoading(true);
        
        try {
            const response = await axios.post('http://localhost:5001/signup', {
                first_name: formData.first_name,
                last_name: formData.last_name,
                email: formData.email,
                username: formData.username,
                password: formData.password
            }, {
                headers: {
                    'Content-Type': 'application/json'
                },
                withCredentials: true
            });
            
            setSuccess('Account created successfully! You can now sign in.');
            
            // Reset form
            setFormData({
                first_name: '',
                last_name: '',
                email: '',
                username: '',
                password: '',
                confirm_password: ''
            });
            
            // Automatically switch to sign in after 2 seconds
            setTimeout(() => {
                setView('signin');
            }, 2000);
            
        } catch (err) {
            console.error('Registration error:', err);
            setError(err.response?.data?.error || 'Registration failed. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <h2>Create an Account</h2>
            {success && <div className="auth-success">{success}</div>}
            {error && <div className="auth-error">{error}</div>}
            
            <form onSubmit={handleSubmit}>
                <input
                    type="text"
                    name="first_name"
                    placeholder="First Name"
                    value={formData.first_name}
                    onChange={handleChange}
                    required
                />
                <input
                    type="text"
                    name="last_name"
                    placeholder="Last Name"
                    value={formData.last_name}
                    onChange={handleChange}
                    required
                />
                <input
                    type="email"
                    name="email"
                    placeholder="Email"
                    value={formData.email}
                    onChange={handleChange}
                    required
                />
                <input
                    type="text"
                    name="username"
                    placeholder="Username"
                    value={formData.username}
                    onChange={handleChange}
                    required
                />
                <input
                    type="password"
                    name="password"
                    placeholder="Password"
                    value={formData.password}
                    onChange={handleChange}
                    required
                />
                <input
                    type="password"
                    name="confirm_password"
                    placeholder="Confirm Password"
                    value={formData.confirm_password}
                    onChange={handleChange}
                    required
                />
                <button type="submit" disabled={loading} className="register-button">
                    {loading ? (
                        <div className="button-content">
                            <div className="spinner"></div>
                            <span>Creating Account...</span>
                        </div>
                    ) : (
                        'Sign Up'
                    )}
                </button>
            </form>
            
            <div className="auth-switch">
                Already have an account? 
                <button 
                    className="signin-button" 
                    onClick={() => setView('signin')}
                >
                    Sign In
                </button>
            </div>
        </div>
    );
};

export default SignUp;