import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import axios from 'axios';
import SignUp from '../features/SignUp';

// Mock axios
jest.mock('axios');

describe('SignUp Component', () => {
    // Setup
    const mockSetShowSignUp = jest.fn();
    const validFormData = {
        first_name: 'John',
        last_name: 'Doe',
        email: 'john.doe@example.com',
        username: 'johndoe',
        password: 'password123',
        confirm_password: 'password123'
    };

    beforeEach(() => {
        jest.clearAllMocks();
    });

    // Test 1: Initial rendering
    test('renders SignUp form with all fields', () => {
        render(<SignUp setShowSignUp={mockSetShowSignUp} />);

        // Check for heading
        expect(screen.getByText('Sign Up')).toBeInTheDocument();

        // Check for all input fields
        expect(screen.getByPlaceholderText('First Name')).toBeInTheDocument();
        expect(screen.getByPlaceholderText('Last Name')).toBeInTheDocument();
        expect(screen.getByPlaceholderText('Email')).toBeInTheDocument();
        expect(screen.getByPlaceholderText('Username')).toBeInTheDocument();
        expect(screen.getByPlaceholderText('Password')).toBeInTheDocument();
        expect(screen.getByPlaceholderText('Confirm Password')).toBeInTheDocument();

        // Check for buttons
        expect(screen.getByRole('button', { name: /sign up/i })).toBeInTheDocument();
        expect(screen.getByRole('button', { name: /back to sign in/i })).toBeInTheDocument();
    });

    // Test 2: Form input validation
    test('validates all fields are required', async () => {
        render(<SignUp setShowSignUp={mockSetShowSignUp} />);

        // Submit the form without filling any fields
        fireEvent.click(screen.getByRole('button', { name: /sign up/i }));

        // Check for validation error
        expect(screen.getByText('All fields are required')).toBeInTheDocument();

        // Axios should not be called
        expect(axios.post).not.toHaveBeenCalled();
    });

    // Test 3: Password confirmation validation
    test('validates passwords match', async () => {
        render(<SignUp setShowSignUp={mockSetShowSignUp} />);

        // Fill out the form with mismatched passwords
        fillFormFields({
            ...validFormData,
            confirm_password: 'differentpassword'
        });

        // Submit the form
        fireEvent.click(screen.getByRole('button', { name: /sign up/i }));

        // Check for password mismatch error
        expect(screen.getByText('Passwords do not match')).toBeInTheDocument();

        // Axios should not be called
        expect(axios.post).not.toHaveBeenCalled();
    });

    // Test 4: Successful signup
    test('submits form successfully and shows success message', async () => {
        // Mock successful API response
        axios.post.mockResolvedValueOnce({ data: { message: 'User created successfully' } });

        render(<SignUp setShowSignUp={mockSetShowSignUp} />);

        // Fill out the form with valid data
        fillFormFields(validFormData);

        // Submit the form
        fireEvent.click(screen.getByRole('button', { name: /sign up/i }));

        // Wait for the success message
        await waitFor(() => {
            expect(screen.getByText('User created successfully')).toBeInTheDocument();
        });

        // Axios should be called with the correct data
        expect(axios.post).toHaveBeenCalledWith('http://localhost:5001/signup', {
            first_name: 'John',
            last_name: 'Doe',
            email: 'john.doe@example.com',
            username: 'johndoe',
            password: 'password123',
            confirm_password: 'password123'
        });

        // After 2 seconds, it should call setShowSignUp(false)
        jest.useFakeTimers();
        jest.advanceTimersByTime(2000);
        expect(mockSetShowSignUp).toHaveBeenCalledWith(false);
        jest.useRealTimers();
    });

    // Test 5: API error handling
    test('handles API errors correctly', async () => {
        // Mock API error
        const errorMessage = 'Username already exists';
        axios.post.mockRejectedValueOnce({
            response: { data: { error: errorMessage } }
        });

        render(<SignUp setShowSignUp={mockSetShowSignUp} />);

        // Fill out the form with valid data
        fillFormFields(validFormData);

        // Submit the form
        fireEvent.click(screen.getByRole('button', { name: /sign up/i }));

        // Wait for the error message
        await waitFor(() => {
            expect(screen.getByText(errorMessage)).toBeInTheDocument();
        });

        // setShowSignUp should not be called
        expect(mockSetShowSignUp).not.toHaveBeenCalled();
    });

    // Test 6: Generic error handling
    test('handles generic errors correctly', async () => {
        // Mock network error with no response object
        axios.post.mockRejectedValueOnce(new Error('Network Error'));

        render(<SignUp setShowSignUp={mockSetShowSignUp} />);

        // Fill out the form with valid data
        fillFormFields(validFormData);

        // Submit the form
        fireEvent.click(screen.getByRole('button', { name: /sign up/i }));

        // Wait for the generic error message
        await waitFor(() => {
            expect(screen.getByText('An error occurred')).toBeInTheDocument();
        });
    });

    // Test 7: Back to Sign In button
    test('clicking "Back to Sign In" button calls setShowSignUp with false', () => {
        render(<SignUp setShowSignUp={mockSetShowSignUp} />);

        // Click the "Back to Sign In" button
        fireEvent.click(screen.getByRole('button', { name: /back to sign in/i }));

        // Check if setShowSignUp was called with false
        expect(mockSetShowSignUp).toHaveBeenCalledWith(false);
    });

    // Helper function to fill out form fields
    function fillFormFields(data) {
        fireEvent.change(screen.getByPlaceholderText('First Name'), {
            target: { value: data.first_name }
        });
        fireEvent.change(screen.getByPlaceholderText('Last Name'), {
            target: { value: data.last_name }
        });
        fireEvent.change(screen.getByPlaceholderText('Email'), {
            target: { value: data.email }
        });
        fireEvent.change(screen.getByPlaceholderText('Username'), {
            target: { value: data.username }
        });
        fireEvent.change(screen.getByPlaceholderText('Password'), {
            target: { value: data.password }
        });
        fireEvent.change(screen.getByPlaceholderText('Confirm Password'), {
            target: { value: data.confirm_password }
        });
    }
});