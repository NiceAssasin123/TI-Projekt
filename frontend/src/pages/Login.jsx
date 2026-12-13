import { useState } from 'react';
import { Navigate, useLocation, useNavigate } from 'react-router-dom';
import {
  Shield,
  LogIn,
  UserPlus,
  AlertCircle,
  CheckCircle2,
  Loader2,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/useAuthStore';
import { extractAuthErrorMessage } from '@/lib/authUtils';

export default function Login({ initialMode = 'login' }) {
  const navigate = useNavigate();
  const location = useLocation();

  const token = useAuthStore((state) => state.token);
  const user = useAuthStore((state) => state.user);
  const setAuth = useAuthStore((state) => state.setAuth);

  const [mode, setMode] = useState(initialMode);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isAdult, setIsAdult] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [successMessage, setSuccessMessage] = useState(null);

  const redirectTo = location.state?.from || '/products';

  // Jeśli użytkownik jest już zalogowany, przekieruj go dalej
  if (token && user) {
    return <Navigate to={redirectTo} replace />;
  }

  const handleModeSwitch = (nextMode) => {
    setMode(nextMode);
    setError(null);
    setSuccessMessage(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitting) return;

    const trimmedEmail = email.trim();
    setError(null);
    setSuccessMessage(null);

    if (!trimmedEmail || !password) {
      setError('Wypełnij adres e-mail oraz hasło.');
      return;
    }

    if (mode === 'register') {
      if (password.length < 6) {
        setError('Hasło musi mieć co najmniej 6 znaków.');
        return;
      }
      if (!isAdult) {
        setError('Musisz potwierdzić ukończenie 18 lat, aby utworzyć konto.');
        return;
      }
    }

    setSubmitting(true);

    try {
      if (mode === 'register') {
        await api.post('/auth/register', {
          email: trimmedEmail,
          password,
          is_adult: isAdult,
        });

        setMode('login');
        setPassword('');
        setIsAdult(false);
        setSuccessMessage(
          'Konto zostało utworzone! Zaloguj się teraz swoimi danymi.'
        );
      } else {
        const response = await api.post('/auth/login', {
          email: trimmedEmail,
          password,
        });

        const { access_token: accessToken, user: loggedUser } = response.data;
        setAuth(accessToken, loggedUser);
        navigate(redirectTo, { replace: true });
      }
    } catch (err) {
      console.error(`Błąd (${mode}):`, err);
      setError(extractAuthErrorMessage(err, mode));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto flex min-h-[calc(100vh-12rem)] max-w-md items-center justify-center p-4 md:p-8">
      <div className="w-full rounded-xl border border-zinc-800 bg-zinc-900/60 p-6 shadow-xl md:p-8">
        {/* Nagłówek */}
        <div className="mb-6 text-center">
          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full border border-zinc-800 bg-zinc-950">
            <Shield className="h-6 w-6 text-zinc-100" />
          </div>
          <h1 className="text-2xl font-bold text-zinc-100">
            {mode === 'login' ? 'Zaloguj się' : 'Utwórz konto'}
          </h1>
          <p className="mt-1 text-sm text-zinc-400">
            {mode === 'login'
              ? 'Zaloguj się, aby złożyć rezerwację w sklepie.'
              : 'Rejestracja jest dostępna wyłącznie dla osób pełnoletnich.'}
          </p>
        </div>

        {/* Przełącznik zakładek Logowanie / Rejestracja */}
        <div className="mb-6 grid grid-cols-2 rounded-lg border border-zinc-800 bg-zinc-950 p-1">
          <button
            type="button"
            onClick={() => handleModeSwitch('login')}
            className={`flex cursor-pointer items-center justify-center gap-2 rounded-md py-2 text-sm font-medium transition-colors ${
              mode === 'login'
                ? 'bg-zinc-800 text-zinc-100'
                : 'text-zinc-400 hover:text-zinc-200'
            }`}
          >
            <LogIn className="h-4 w-4" />
            Logowanie
          </button>
          <button
            type="button"
            onClick={() => handleModeSwitch('register')}
            className={`flex cursor-pointer items-center justify-center gap-2 rounded-md py-2 text-sm font-medium transition-colors ${
              mode === 'register'
                ? 'bg-zinc-800 text-zinc-100'
                : 'text-zinc-400 hover:text-zinc-200'
            }`}
          >
            <UserPlus className="h-4 w-4" />
            Rejestracja
          </button>
        </div>

        {location.state?.from === '/cart' && !successMessage && (
          <div className="mb-4 rounded-lg border border-zinc-700 bg-zinc-950/80 p-3 text-xs text-zinc-300">
            Po zalogowaniu wrócisz automatycznie do swojego koszyka — wybrane
            produkty nadal tam czekają.
          </div>
        )}

        {successMessage && (
          <div className="mb-4 flex items-start gap-2 rounded-lg border border-emerald-500/40 bg-emerald-500/10 p-3 text-sm text-emerald-400">
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{successMessage}</span>
          </div>
        )}

        {error && (
          <div className="mb-4 flex items-start gap-2 rounded-lg border border-red-500/50 bg-red-500/10 p-3 text-sm text-red-400">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label
              htmlFor="auth-email"
              className="mb-1.5 block text-sm font-medium text-zinc-300"
            >
              Adres e-mail
            </label>
            <Input
              id="auth-email"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="klient@example.com"
              className="border-zinc-800 bg-zinc-950 text-zinc-100 placeholder:text-zinc-500 focus-visible:ring-zinc-700"
            />
          </div>

          <div>
            <label
              htmlFor="auth-password"
              className="mb-1.5 block text-sm font-medium text-zinc-300"
            >
              Hasło
            </label>
            <Input
              id="auth-password"
              type="password"
              autoComplete={
                mode === 'login' ? 'current-password' : 'new-password'
              }
              required
              minLength={mode === 'register' ? 6 : undefined}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={
                mode === 'register' ? 'Minimum 6 znaków' : 'Wpisz hasło'
              }
              className="border-zinc-800 bg-zinc-950 text-zinc-100 placeholder:text-zinc-500 focus-visible:ring-zinc-700"
            />
          </div>

          {mode === 'register' && (
            <div className="rounded-lg border border-zinc-800 bg-zinc-950/70 p-3.5">
              <label className="flex cursor-pointer items-start gap-3 text-xs leading-relaxed text-zinc-300">
                <input
                  type="checkbox"
                  checked={isAdult}
                  onChange={(e) => setIsAdult(e.target.checked)}
                  className="mt-0.5 h-4 w-4 shrink-0 rounded border-zinc-700 bg-zinc-900 text-red-500 focus:ring-red-500/20"
                />
                <span>
                  Oświadczam, że mam ukończone <strong>18 lat</strong> i jestem
                  osobą pełnoletnią uprawnioną do założenia konta w sklepie.
                </span>
              </label>
            </div>
          )}

          <Button
            type="submit"
            size="lg"
            disabled={submitting}
            className="w-full bg-zinc-100 text-base text-zinc-950 hover:bg-zinc-300"
          >
            {submitting ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                {mode === 'login' ? 'Logowanie...' : 'Tworzenie konta...'}
              </>
            ) : mode === 'login' ? (
              'Zaloguj się'
            ) : (
              'Zarejestruj się'
            )}
          </Button>
        </form>
      </div>
    </div>
  );
}