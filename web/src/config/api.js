/**
 * API Configuration
 * Centralized API URL management
 */

// Get API URL from environment variable or use default
export const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Export for easy importing
export default API_URL;

