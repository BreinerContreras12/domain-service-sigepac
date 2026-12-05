import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './auth/AuthContext'
import { RutaProtegida } from './auth/RutaProtegida'
import { Layout } from './components/Layout'
import { EstadoCuentaPage } from './pages/EstadoCuentaPage'
import { InicioPage } from './pages/InicioPage'
import { LoginPage } from './pages/LoginPage'
import { NegocioFormPage } from './pages/NegocioFormPage'
import { NegociosPage } from './pages/NegociosPage'

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route element={<RutaProtegida />}>
            <Route element={<Layout />}>
              <Route index element={<InicioPage />} />
              <Route path="negocios" element={<NegociosPage />} />
              <Route path="negocios/nuevo" element={<NegocioFormPage />} />
              <Route path="negocios/:id" element={<EstadoCuentaPage />} />
              <Route path="negocios/:id/editar" element={<NegocioFormPage />} />
            </Route>
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
