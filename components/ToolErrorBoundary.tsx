/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React from 'react';

interface ToolErrorBoundaryProps {
  children: React.ReactNode;
  toolName: string;
  onBack: () => void;
}

interface ToolErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
}

class ToolErrorBoundary extends React.Component<ToolErrorBoundaryProps, ToolErrorBoundaryState> {
  constructor(props: ToolErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error: Error): ToolErrorBoundaryState {
    return { hasError: true, error };
  }

  componentDidCatch(_error: Error, _errorInfo: React.ErrorInfo): void {
    console.error(`[ToolErrorBoundary] ${this.props.toolName} crashed`);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex items-center justify-center min-h-[50vh] px-6">
          {/* The system's one typeface and ink; the mark stands bare, with no tinted tile behind it (the skill's
              "Never ship"). Found when this message was first photographed, 2 Dec 2026. Words unchanged. */}
          <div className="text-center max-w-sm" role="alert">
            <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center text-[var(--ink-primary)]">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <circle cx="12" cy="12" r="10" />
                <line x1="12" y1="8" x2="12" y2="12" />
                <line x1="12" y1="16" x2="12.01" y2="16" />
              </svg>
            </div>
            <h2 className="t-heading mb-2 text-[var(--ink-primary)]">
              Something went wrong with {this.props.toolName}
            </h2>
            <p className="t-sub mb-6">
              This tool ran into an issue. Your progress is safe — head back and try again.
            </p>
            {this.state.error && (
              <p className="t-meta mb-6 break-words">
                {this.state.error.message}
              </p>
            )}
            <button
              onClick={this.props.onBack}
              className="ui-part ui-btn ui-btn--main"
            >
              Back to the Launchpad
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ToolErrorBoundary;
