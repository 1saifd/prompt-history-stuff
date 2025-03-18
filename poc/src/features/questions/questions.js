import React, { useState, useEffect, useCallback } from 'react';
import { getSuggestedQuestions, getQuestionAnswer } from '../../services/api';
import '../../styles/questions.css';

function QuestionsTab({ concept }) {
    const [suggestedQuestions, setSuggestedQuestions] = useState([]);
    const [customQuestion, setCustomQuestion] = useState('');
    const [selectedQuestion, setSelectedQuestion] = useState(null);
    const [answer, setAnswer] = useState('');
    const [loading, setLoading] = useState(true);
    const [answerLoading, setAnswerLoading] = useState(false);

    const fetchSuggestedQuestions = useCallback(async () => {
        setLoading(true);
        try {
            const data = await getSuggestedQuestions(concept);
            setSuggestedQuestions(data.suggested_questions || []);
        } catch (error) {
            console.error('Error fetching suggested questions:', error);
            setSuggestedQuestions([]);
        } finally {
            setLoading(false);
        }
    }, [concept]);

    useEffect(() => {
        if (concept) {
            fetchSuggestedQuestions();
        } else {
            // If no concept is provided, set default state
            setLoading(false);
            setSuggestedQuestions([]);
        }
    }, [concept, fetchSuggestedQuestions]);

    const handleQuestionSelect = async (question) => {
        setSelectedQuestion(question);
        await getAnswer(question);
    };

    const handleCustomQuestionSubmit = async (e) => {
        e.preventDefault();
        if (customQuestion.trim()) {
            setSelectedQuestion(customQuestion);
            await getAnswer(customQuestion);
        }
    };

    const getAnswer = async (question) => {
        setAnswerLoading(true);
        try {
            const data = await getQuestionAnswer(concept, question);
            setAnswer(data.answer || 'No answer provided');
        } catch (error) {
            console.error('Error getting answer:', error);
            setAnswer('Sorry, there was an error processing your question.');
        } finally {
            setAnswerLoading(false);
        }
    };

    return (
        <div className="questions-container">
            <div className="questions-panel">
                <h3>Help</h3>

                <form className="question-form" onSubmit={handleCustomQuestionSubmit}>
                    <div className="search-container">
                        <input
                            type="text"
                            placeholder="Ask your own question..."
                            value={customQuestion}
                            onChange={(e) => setCustomQuestion(e.target.value)}
                            className="question-input"
                        />
                        <button type="submit" className="search-button">Ask</button>
                    </div>
                </form>

                {loading ? (
                    <div className="loading-container">Loading questions...</div>
                ) : suggestedQuestions.length > 0 ? (
                    <>
                        <h4 className="suggestions-header">Suggestions</h4>
                        <div style={{ height: '10px' }}></div>
                        <ul className="question-list">
                            {suggestedQuestions.map((question, index) => (
                                <li
                                    key={index}
                                    className={`question-item ${selectedQuestion === question ? 'selected' : ''}`}
                                    onClick={() => handleQuestionSelect(question)}
                                >
                                    {question}
                                </li>
                            ))}
                        </ul>
                    </>
                ) : (
                    <div className="no-questions">
                        No suggested questions available. Try entering a more detailed concept description.
                    </div>
                )}
            </div>

            <div className="answer-panel">
                {selectedQuestion ? (
                    <div>
                        <h3 className="selected-question-header">{selectedQuestion}</h3>

                        {answerLoading ? (
                            <div className="loading-container">Getting answer...</div>
                        ) : (
                            <div className="answer-content">
                                {answer}
                            </div>
                        )}
                    </div>
                ) : (
                    <div className="placeholder-message">
                        Select a question or ask your own to get answers about your concept
                    </div>
                )}
            </div>
        </div>
    );
}

export default QuestionsTab;