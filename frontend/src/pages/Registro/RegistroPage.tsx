import { PublicAuthLayout } from '@/components/application/PublicAuthLayout';
import { RegistroForm } from '@/components/application/RegistroForm';

export function RegistroPage() {
  return (
    <PublicAuthLayout>
      <RegistroForm />
    </PublicAuthLayout>
  );
}
