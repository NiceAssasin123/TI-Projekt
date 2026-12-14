import { describe, it, expect } from 'vitest';
import { extractAuthErrorMessage } from './authUtils';

describe('extractAuthErrorMessage', () => {
  it('tłumaczy błąd 400 przy zajętym adresie e-mail', () => {
    const err = {
      response: { status: 400, data: { detail: 'Email already registered' } },
    };
    expect(extractAuthErrorMessage(err, 'register')).toBe(
      'Konto o podanym adresie e-mail już istnieje.'
    );
  });

  it('tłumaczy błąd 400 przy braku pełnoletności', () => {
    const err = {
      response: {
        status: 400,
        data: { detail: 'You must be at least 18 years old to register' },
      },
    };
    expect(extractAuthErrorMessage(err, 'register')).toBe(
      'Musisz mieć ukończone 18 lat, aby się zarejestrować.'
    );
  });

  it('tłumaczy błąd 401 przy złych danych logowania', () => {
    const err = {
      response: { status: 401, data: { detail: 'Invalid email or password' } },
    };
    expect(extractAuthErrorMessage(err, 'login')).toBe(
      'Nieprawidłowy adres e-mail lub hasło.'
    );
  });

  it('obsługuje błąd walidacji 422 z tablicą Pydantic dla hasła', () => {
    const err = {
      response: {
        status: 422,
        data: {
          detail: [
            { loc: ['body', 'password'], msg: 'String should have at least 6 characters' },
          ],
        },
      },
    };
    expect(extractAuthErrorMessage(err, 'register')).toBe(
      'Hasło musi mieć co najmniej 6 znaków.'
    );
  });
});