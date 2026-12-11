import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import SpamDetection from './SpamDetection';

describe('SpamDetection', () => {
  it('renders heading and button', () => {
    render(<SpamDetection />);
    expect(screen.getByText(/Spam Detection/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Analyze Message/i })).toBeInTheDocument();
  });
});
