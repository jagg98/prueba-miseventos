import { LoginForm } from '@/components/application/LoginForm';
import { PublicAuthLayout } from '@/components/application/PublicAuthLayout';

export function LoginPage() {
  return (
    <PublicAuthLayout>
      <LoginForm />
    </PublicAuthLayout>
  );
}
