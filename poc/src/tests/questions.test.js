import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import QuestionsTab from '../questions';
import { getSuggestedQuestions, getQuestionAnswer } from '../../../services/api';

// Mock the API service
jest.mock('../../../services/api');

describe('QuestionsTab Component', () => {
    // Sample data for tests
    const mockConcept = "Create a social media platform for pet owners";
    const mockSuggestedQuestions = [
        "What features should the platform have?",
        "How will users create profiles?",
        "What privacy settings should be available?",
        "How will the feed algorithm work?",
        "What monetization strategies could be used?"
    ];
    const mockAnswer = "The platform should include features such as user profiles, photo sharing, comment sections, direct messaging, and event planning specific to pet activities.";

    // Reset mocks before each test
    beforeEach(() => {
        jest.clearAllMocks();

        // Default mock implementations
        getSuggestedQuestions.mockResolvedValue({
            suggested_questions: mockSuggestedQuestions
        });

        getQuestionAnswer.mockResolvedValue({
            answer: mockAnswer
        });

        // Mock console.error for clean test output
        jest.spyOn(console, 'error').mockImplementation(() => { });
    });

    // Restore console after tests
    afterEach(() => {
        console.error.mockRestore();
    });

    // Test 1: Initial rendering without concept
    test('renders empty state when no concept is provided', async () => {
        render(<QuestionsTab concept="" />);

        // Should show the help title
        expect(screen.getByText('Help')).toBeInTheDocument();

        // Should show the custom question input and ask button
        expect(screen.getByPlaceholderText('Ask your own question...')).toBeInTheDocument();
        expect(screen.getByRole('button', { name: /ask/i })).toBeInTheDocument();

        // Wait for loading to finish (shouldn't be long since no API call)
        await waitFor(() => {
            expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
        });

        // Should show the "no questions" message
        expect(screen.getByText('No suggested questions available. Try entering a more detailed concept description.')).toBeInTheDocument();

        // Should show the placeholder in the answer panel
        expect(screen.getByText('Select a question or ask your own to get answers about your concept')).toBeInTheDocument();

        // API should not have been called
        expect(getSuggestedQuestions).not.toHaveBeenCalled();
    });

    // Test 2: Rendering with a concept
    test('fetches and displays suggested questions when concept is provided', async () => {
        render(<QuestionsTab concept={mockConcept} />);

        // Should show loading initially
        expect(screen.getByText('Loading questions...')).toBeInTheDocument();

        // API should be called with the concept
        expect(getSuggestedQuestions).toHaveBeenCalledWith(mockConcept);

        // Wait for questions to load
        await waitFor(() => {
            expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
        });

        // Should show the "Suggestions" header
        expect(screen.getByText('Suggestions')).toBeInTheDocument();

        // All suggested questions should be displayed
        mockSuggestedQuestions.forEach(question => {
            expect(screen.getByText(question)).toBeInTheDocument();
        });
    });

    // Test 3: Selecting a question
    test('displays answer when a suggested question is selected', async () => {
        render(<QuestionsTab concept={mockConcept} />);

        // Wait for questions to load
        await waitFor(() => {
            expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
        });

        // Select the first question
        fireEvent.click(screen.getByText(mockSuggestedQuestions[0]));

        // Should show loading state for answer
        expect(screen.getByText('Getting answer...')).toBeInTheDocument();

        // API should be called with concept and question
        expect(getQuestionAnswer).toHaveBeenCalledWith(mockConcept, mockSuggestedQuestions[0]);

        // Wait for answer to load
        await waitFor(() => {
            expect(screen.queryByText('Getting answer...')).not.toBeInTheDocument();
        });

        // Selected question should be displayed in the header
        const questionHeaders = screen.getAllByText(mockSuggestedQuestions[0]);
        expect(questionHeaders.length).toBeGreaterThanOrEqual(1);

        // Answer should be displayed
        expect(screen.getByText(mockAnswer)).toBeInTheDocument();
    });

    // Test 4: Asking a custom question
    test('handles custom question submission', async () => {
        render(<QuestionsTab concept={mockConcept} />);

        // Wait for initial loading to complete
        await waitFor(() => {
            expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
        });

        // Type a custom question
        const customQuestion = "How should the platform handle photo uploads?";
        const inputField = screen.getByPlaceholderText('Ask your own question...');
        fireEvent.change(inputField, { target: { value: customQuestion } });
        expect(inputField.value).toBe(customQuestion);

        // Submit the question
        fireEvent.click(screen.getByRole('button', { name: /ask/i }));

        // Should show loading state for answer
        expect(screen.getByText('Getting answer...')).toBeInTheDocument();

        // API should be called with concept and custom question
        expect(getQuestionAnswer).toHaveBeenCalledWith(mockConcept, customQuestion);

        // Wait for answer to load
        await waitFor(() => {
            expect(screen.queryByText('Getting answer...')).not.toBeInTheDocument();
        });

        // Custom question should be displayed in the header
        expect(screen.getByText(customQuestion)).toBeInTheDocument();

        // Answer should be displayed
        expect(screen.getByText(mockAnswer)).toBeInTheDocument();
    });

    // Test 5: Error handling for suggested questions
    test('handles error when fetching suggested questions', async () => {
        // Mock API error
        getSuggestedQuestions.mockRejectedValueOnce(new Error('Network error'));

        render(<QuestionsTab concept={mockConcept} />);

        // Should show loading initially
        expect(screen.getByText('Loading questions...')).toBeInTheDocument();

        // Wait for error handling
        await waitFor(() => {
            expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
        });

        // Should show the "no questions" message
        expect(screen.getByText('No suggested questions available. Try entering a more detailed concept description.')).toBeInTheDocument();

        // Error should have been logged (we're mocking console.error)
        expect(console.error).toHaveBeenCalled();
    });

    // Test 6: Error handling for answers
    test('handles error when fetching answer', async () => {
        // Mock API success for questions but error for answer
        getQuestionAnswer.mockRejectedValueOnce(new Error('Failed to get answer'));

        render(<QuestionsTab concept={mockConcept} />);

        // Wait for questions to load
        await waitFor(() => {
            expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
        });

        // Select the first question
        fireEvent.click(screen.getByText(mockSuggestedQuestions[0]));

        // Should show loading state for answer
        expect(screen.getByText('Getting answer...')).toBeInTheDocument();

        // Wait for error handling
        await waitFor(() => {
            expect(screen.queryByText('Getting answer...')).not.toBeInTheDocument();
        });

        // Error message should be displayed
        expect(screen.getByText('Sorry, there was an error processing your question.')).toBeInTheDocument();
    });

    // Test 7: Empty custom question handling
    test('does not submit empty custom questions', async () => {
        render(<QuestionsTab concept={mockConcept} />);

        // Wait for questions to load
        await waitFor(() => {
            expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
        });

        // Try to submit with empty input (the default state)
        fireEvent.submit(screen.getByRole('form'));

        // API should not have been called
        expect(getQuestionAnswer).not.toHaveBeenCalled();

        // Placeholder message should still be visible
        expect(screen.getByText('Select a question or ask your own to get answers about your concept')).toBeInTheDocument();
    });

    // Test 8: Changing concept refreshes questions
    test('fetches new suggestions when concept changes', async () => {
        const { rerender } = render(<QuestionsTab concept={mockConcept} />);

        // Wait for initial questions to load
        await waitFor(() => {
            expect(getSuggestedQuestions).toHaveBeenCalledWith(mockConcept);
            expect(screen.queryByText('Loading questions...')).not.toBeInTheDocument();
        });

        // Clear mocks to track new calls
        jest.clearAllMocks();

        // Update the component with a new concept
        const newConcept = "Create an e-commerce website for handmade crafts";
        rerender(<QuestionsTab concept={newConcept} />);

        // Loading should be visible again
        expect(screen.getByText('Loading questions...')).toBeInTheDocument();

        // API should be called again with new concept
        expect(getSuggestedQuestions).toHaveBeenCalledWith(newConcept);
    });
});