import { zodResolver } from '@hookform/resolvers/zod';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { Link, useNavigate } from 'react-router-dom';

import { Button } from '@/components/ui/Button/Button';
import { ErrorMessage } from '@/components/ui/ErrorMessage/ErrorMessage';
import { Input } from '@/components/ui/Input/Input';
import { registroFormSchema, type RegistroFormValues } from '@/domain/schemas/forms.schema';
import { getErrorMessage } from '@/lib/httpErrors';
import { useAuth } from '@/hooks/useAuth';

import styles from './AuthForms.module.css';

export function RegistroForm() {
  const { register: registerUser } = useAuth();
  const navigate = useNavigate();
  const [submitError, setSubmitError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegistroFormValues>({
    resolver: zodResolver(registroFormSchema),
    defaultValues: { email: '', password: '', confirmPassword: '', nombre: '' },
  });

  const onSubmit = handleSubmit(async (data) => {
    setSubmitError(null);
    try {
      await registerUser({
        email: data.email,
        password: data.password,
        nombre: data.nombre,
      });
      navigate('/', { replace: true });
    } catch (e) {
      setSubmitError(getErrorMessage(e));
    }
  });

  return (
    <form className={styles.form} onSubmit={onSubmit} noValidate>
      <h1 className={styles.title}>Crear cuenta</h1>
      <p className={styles.hint}>Se registra como asistente. Un admin puede cambiar tu rol después.</p>
      <ErrorMessage message={submitError} />
      <Input label="Nombre" autoComplete="name" {...register('nombre')} error={errors.nombre?.message} />
      <Input label="Email" type="email" autoComplete="email" {...register('email')} error={errors.email?.message} />
      <Input
        label="Contraseña"
        type="password"
        autoComplete="new-password"
        {...register('password')}
        error={errors.password?.message}
      />
      <Input
        label="Confirmar contraseña"
        type="password"
        autoComplete="new-password"
        {...register('confirmPassword')}
        error={errors.confirmPassword?.message}
      />
      <Button type="submit" variant="primary" loading={isSubmitting} className={styles.submit}>
        Registrarme
      </Button>
      <p className={styles.footer}>
        ¿Ya tenés cuenta? <Link to="/login">Iniciá sesión</Link>
      </p>
    </form>
  );
}
