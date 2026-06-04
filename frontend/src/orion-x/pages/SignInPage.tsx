import { Link, useSearchParams } from "react-router-dom";
import { AuthPageLayout } from "../layout/AuthPageLayout";
import { AuthForm } from "../layout/AuthForm";

export function SignInPage() {
  const [params] = useSearchParams();
  const redirectTo = params.get("next") || "/app/brief";

  return (
    <AuthPageLayout
      title="Welcome back"
      subtitle="Sign in to sync research sessions and access your scientific workspace."
      footer={
        <p>
          New to ORION? <Link to="/register">Create an account</Link>
        </p>
      }
    >
      <AuthForm mode="signin" redirectTo={redirectTo} />
    </AuthPageLayout>
  );
}
