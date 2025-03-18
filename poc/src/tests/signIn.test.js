import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import axios from 'axios';
import SignIn from '../SignIn';

// Mock axios
jest.mock('axios');

describe('SignIn Component', () => {
    // Setup and teardown
    beforeEach(() => {
        // Clear all mocks before each test
        jest.clearAllMocks();
        // Clear localStorage
        localStorage.clear();
    });

    // Test rendering
    test('renders the sign in form', () => {
        render(<SignIn setAuth={jest.fn()} />);

        // Check for heading
        expect(screen.getByText('Sign In')).toBeInTheDocument();

        // Check for form elements
        expect(screen.getByPlaceholderText('Username')).toBeInTheDocument();
        expect(screen.getByPlaceholderText('Password')).toBeInTheDocument();
        expect(screen.getByRole('button', { name: /sign in/i })).toBeInTheDocument();

        // No error message initially
        expect(screen.queryByText('Invalid credentials')).not.toBeInTheDocument();
    });

    // Test successful login
    test('submits form and logs in successfully', async () => {
        // Mock the API response
        const mockToken = 'mock-jwt-token';
        axios.post.mockResolvedValueOnce({ data: { access_token: mockToken } });

        // Mock the setAuth function
        const mockSetAuth = jest.fn();

        render(<SignIn setAuth={mockSetAuth} />);

        // Fill in the form
        fireEvent.change(screen.getByPlaceholderText('Username'), {
            target: { value: 'testuser' }
        });
        fireEvent.change(screen.getByPlaceholderText('Password'), {
            target: { value: 'password123' }
        });

        // Submit the form
        fireEvent.click(screen.getByRole('button', { name: /sign in/i }));

        // Wait for async operations to complete
        await waitFor(() => {
            // Check that axios.post was called correctly
            expect(axios.post).toHaveBeenCalledWith(
                'http://localhost:5001/signin',
                { username: 'testuser', password: 'password123' }
            );

            // Check that localStorage was updated
            expect(localStorage.getItem('token')).toBe(mockToken);

            // Check that setAuth was called
            expect(mockSetAuth).toHaveBeenCalledWith(true);
        });
    });

    // Test failed login
    test('shows error message when login fails', async () => {
        // Mock API error
        axios.post.mockRejectedValueOnce(new Error('Invalid credentials'));

        render(<SignIn setAuth={jest.fn()} />);

        // Fill in the form
        fireEvent.change(screen.getByPlaceholderText('Username'), {
            target: { value: 'wronguser' }
        });
        fireEvent.change(screen.getByPlaceholderText('Password'), {
            target: { value: 'wrongpass' }
        });

        // Submit the form
        fireEvent.click(screen.getByRole('button', { name: /sign in/i }));

        // Wait for error message to appear
        await waitFor(() => {
            expect(screen.getByText('Invalid credentials')).toBeInTheDocument();
        });

        // Check that localStorage wasn't updated
        expect(localStorage.getItem('token')).toBeNull();
    });

    // Test input change handlers
    test('updates state on input changes', () => {
        render(<SignIn setAuth={jest.fn()} />);

        // Username input
        const usernameInput = screen.getByPlaceholderText('Username');
        fireEvent.change(usernameInput, { target: { value: 'newuser' } });
        expect(usernameInput.value).toBe('newuser');

        // Password input
        const passwordInput = screen.getByPlaceholderText('Password');
        fireEvent.change(passwordInput, { target: { value: 'newpass' } });
        expect(passwordInput.value).toBe('newpass');
    });

    // Test form submission prevention
    test('prevents default form submission', () => {
        render(<SignIn setAuth={jest.fn()} />);

        // Mock preventDefault
        const mockPreventDefault = jest.fn();

        // Get the form and trigger submit event directly
        const form = screen.getByRole('button', { name: /sign in/i }).closest('form');
        fireEvent.submit(form, { preventDefault: mockPreventDefault });

        // Check that preventDefault was called
        expect(mockPreventDefault).toHaveBeenCalled();
    });

    // Test error handling for network errors
    test('handles network errors', async () => {
        // Mock network error
        axios.post.mockRejectedValueOnce({
            response: { status: 500, data: { error: 'Server error' } }
        });

        render(<SignIn setAuth={jest.fn()} />);

        // Fill and submit the form
        fireEvent.change(screen.getByPlaceholderText('Username'), {
            target: { value: 'testuser' }
        });
        fireEvent.change(screen.getByPlaceholderText('Password'), {
            target: { value: 'password123' }
        });
        fireEvent.click(screen.getByRole('button', { name: /sign in/i }));

        // Check for error message
        await waitFor(() => {
            expect(screen.getByText('Invalid credentials')).toBeInTheDocument();
        });
    });
});