import { useEffect, useState } from 'react'

export function SettingsPage() {
  const [theme, setTheme] = useState(() => {
    return localStorage.getItem('theme') || 'light'
  })

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('theme', theme)
  }, [theme])

  const handleLogout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('auth_user')
    window.location.reload()
  }

  return (
    <section className="page settings-page">
      <div className="page-copy">
        <p className="eyebrow">Settings</p>
        <h2>Ayarlar</h2>
        <p>Görünüm ve oturum ayarlarını buradan yönet.</p>
      </div>

      <div className="panel settings-panel">
        <div className="panel-head">
          <strong>Görünüm</strong>
        </div>

        <div className="settings-row">
          <div>
            <strong>Tema</strong>
            <p>Açık veya koyu tema seç.</p>
          </div>

          <select
            value={theme}
            onChange={(event) => setTheme(event.target.value)}
          >
            <option value="light">Light</option>
            <option value="dark">Dark</option>
          </select>
        </div>
      </div>

      <div className="panel settings-panel">
        <div className="panel-head">
          <strong>Oturum</strong>
        </div>

        <div className="settings-row">
          <div>
            <strong>Çıkış yap</strong>
            <p>Token temizlenir ve giriş ekranına dönersin.</p>
          </div>

          <button type="button" className="danger-button" onClick={handleLogout}>
            Çıkış yap
          </button>
        </div>
      </div>
    </section>
  )
}

export default SettingsPage