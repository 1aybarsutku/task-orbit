import { useState } from 'react'
import { loginUser, registerUser } from '../api/workspaceApi'

export function AuthPage({ onAuthSuccess }) {
  const [loginForm, setLoginForm] = useState({
    email: '',
    password: '',
  })

  const [registerForm, setRegisterForm] = useState({
    full_name: '',
    email: '',
    password: '',
    tenant_name: '',
  })

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleLogin = async (event) => {
    event.preventDefault()
    setLoading(true)
    setError('')

    try {
      const data = await loginUser(loginForm)

      localStorage.setItem('access_token', data.access_token)
      localStorage.setItem('refresh_token', data.refresh_token)
      localStorage.setItem('auth_user', JSON.stringify(data.user))

      onAuthSuccess()
    } catch (err) {
      setError(err.message || 'Giriş yapılamadı')
    } finally {
      setLoading(false)
    }
  }

  const handleRegister = async (event) => {
    event.preventDefault()
    setLoading(true)
    setError('')

    try {
      const data = await registerUser({
        full_name: registerForm.full_name,
        email: registerForm.email,
        password: registerForm.password,
        tenant_name: registerForm.tenant_name || null,
        role: 'owner',
      })

      localStorage.setItem('access_token', data.access_token)
      localStorage.setItem('refresh_token', data.refresh_token)
      localStorage.setItem('auth_user', JSON.stringify(data.user))

      onAuthSuccess()
    } catch (err) {
      setError(err.message || 'Kayıt olunamadı')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-card">
        <div className="auth-copy">
          <p className="eyebrow">Workspace</p>
          <h1>Giriş Yap</h1>
          <p>Hesabın varsa giriş yap. Hesabın yoksa alttan kayıt ol.</p>
        </div>

        {error && <p className="error-message">{error}</p>}

        <form className="auth-form" onSubmit={handleLogin}>
          <h2>Giriş Yap</h2>

          <input
            type="email"
            placeholder="Email"
            value={loginForm.email}
            onChange={(event) =>
              setLoginForm((prev) => ({ ...prev, email: event.target.value }))
            }
            required
          />

          <input
            type="password"
            placeholder="Şifre"
            value={loginForm.password}
            onChange={(event) =>
              setLoginForm((prev) => ({ ...prev, password: event.target.value }))
            }
            required
          />

          <button type="submit" className="ghost-button" disabled={loading}>
            {loading ? 'Giriş yapılıyor...' : 'Giriş Yap'}
          </button>
        </form>

        <div className="auth-divider">veya</div>

        <form className="auth-form" onSubmit={handleRegister}>
          <h2>Kayıt Ol</h2>

          <input
            type="text"
            placeholder="Ad Soyad"
            value={registerForm.full_name}
            onChange={(event) =>
              setRegisterForm((prev) => ({
                ...prev,
                full_name: event.target.value,
              }))
            }
            required
          />

          <input
            type="email"
            placeholder="Email"
            value={registerForm.email}
            onChange={(event) =>
              setRegisterForm((prev) => ({ ...prev, email: event.target.value }))
            }
            required
          />

          <input
            type="password"
            placeholder="Şifre"
            value={registerForm.password}
            onChange={(event) =>
              setRegisterForm((prev) => ({
                ...prev,
                password: event.target.value,
              }))
            }
            required
          />

          <input
            type="text"
            placeholder="Workspace / Tenant adı"
            value={registerForm.tenant_name}
            onChange={(event) =>
              setRegisterForm((prev) => ({
                ...prev,
                tenant_name: event.target.value,
              }))
            }
          />

          <button type="submit" className="ghost-button" disabled={loading}>
            {loading ? 'Kayıt yapılıyor...' : 'Kayıt Ol'}
          </button>
        </form>
      </section>
    </main>
  )
}

export default AuthPage