export function extractAuthErrorMessage(error, mode = 'login') {
  const status = error?.response?.status;
  const detail = error?.response?.data?.detail;

  if (typeof detail === 'string') {
    const normalized = detail.toLowerCase();

    if (normalized.includes('email already registered')) {
      return 'Konto o podanym adresie e-mail już istnieje.';
    }
    if (normalized.includes('18 years old')) {
      return 'Musisz mieć ukończone 18 lat, aby się zarejestrować.';
    }
    if (normalized.includes('invalid email or password')) {
      return 'Nieprawidłowy adres e-mail lub hasło.';
    }

    return detail;
  }

  if (Array.isArray(detail) && detail.length > 0) {
    const firstIssue = detail[0];
    const field = firstIssue?.loc?.[firstIssue.loc.length - 1];

    if (field === 'email') {
      return 'Podaj poprawny adres e-mail.';
    }
    if (field === 'password') {
      return 'Hasło musi mieć co najmniej 6 znaków.';
    }
    if (field === 'is_adult') {
      return 'Musisz potwierdzić ukończenie 18 lat.';
    }

    return firstIssue?.msg || 'Wprowadzono niepoprawne dane formularza.';
  }

  if (status === 401) {
    return 'Nieprawidłowy adres e-mail lub hasło.';
  }
  if (status === 400) {
    return mode === 'register'
      ? 'Nie udało się utworzyć konta. Sprawdź wprowadzone dane.'
      : 'Nieprawidłowe żądanie.';
  }
  if (status === 422) {
    return 'Sprawdź poprawność adresu e-mail i długość hasła (min. 6 znaków).';
  }

  return 'Wystąpił błąd połączenia z serwerem. Spróbuj ponownie.';
}