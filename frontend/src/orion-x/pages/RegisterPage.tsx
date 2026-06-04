import { Link } from "react-router-dom";
import { AuthPageLayout } from "../layout/AuthPageLayout";
import { AuthForm } from "../layout/AuthForm";

export function RegisterPage() {
  return (
    <AuthPageLayout
      title="Create your account"
      subtitle="Start generating reviewer-grade scientific intelligence in minutes."
      footer={
        <p>
          Already have an account? <Link to="/sign-in">Sign in</Link>
        </p>
      }
    >
      <AuthForm mode="register" redirectTo="/app/brief" />
    </AuthPageLayout>
  );
}
