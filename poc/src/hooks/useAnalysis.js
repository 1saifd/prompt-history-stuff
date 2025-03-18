import { useState, useEffect } from 'react';
import { fetchAnalysis, submitAnalysis } from '../services/api';

export const useAnalysis = () => {
  const [input, setInput] = useState('');
  const [response, setResponse] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    handleFetchAnalysis();
  }, []);

  const handleFetchAnalysis = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchAnalysis();
      setAnalysis(data);
    } catch (error) {
      console.error('Error:', error);
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setResponse('');

    try {
      const data = await submitAnalysis(input);
      setAnalysis(data);
    } catch (error) {
      console.error('Error:', error);
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  const loadSavedAnalysis = async (savedAnalysis) => {
    setLoading(true);
    try {
      if (savedAnalysis && typeof savedAnalysis === 'object') {
        setAnalysis(savedAnalysis);
        return savedAnalysis;
      }
      return null;
    } catch (error) {
      console.error('Error loading saved analysis:', error);
      setError('Failed to load saved analysis');
      return null;
    } finally {
      setLoading(false);
    }
  };

  return {
    input,
    setInput,
    response,
    analysis,
    loading,
    error,
    handleSubmit,
    loadSavedAnalysis
  };
};
