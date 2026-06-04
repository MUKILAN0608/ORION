import { Component, type ErrorInfo, type ReactNode } from "react";

type Props = { children: ReactNode };
type State = { error: Error | null };

export class AppErrorBoundary extends Component<Props, State> {
  state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("[ORION UI]", error, info.componentStack);
  }

  render() {
    if (this.state.error) {
      return (
        <div className="ox-fatal-error">
          <h1>ORION UI error</h1>
          <p>{this.state.error.message}</p>
          <button type="button" className="ox-btn-primary" onClick={() => window.location.reload()}>
            Reload
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}
