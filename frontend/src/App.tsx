import { useState } from 'react'

type Vista = 'inicio' | 'nuevo' | 'resultados'

function App() {
  const [vista, setVista] = useState<Vista>('inicio')

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div>
            <h1 className="text-xl font-semibold">Smart CV Filter</h1>
            <p className="text-sm text-slate-500">
              Filtrado local de CVs por keywords + IA
            </p>
          </div>
          <nav className="flex gap-2">
            <button
              className={`rounded-md px-3 py-2 text-sm ${vista === 'inicio' ? 'bg-slate-900 text-white' : 'bg-slate-100 hover:bg-slate-200'}`}
              onClick={() => setVista('inicio')}
            >
              Procesos
            </button>
            <button
              className={`rounded-md px-3 py-2 text-sm ${vista === 'nuevo' ? 'bg-slate-900 text-white' : 'bg-slate-100 hover:bg-slate-200'}`}
              onClick={() => setVista('nuevo')}
            >
              Nuevo proceso
            </button>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-8">
        {vista === 'inicio' && (
          <section className="rounded-lg border bg-white p-6">
            <h2 className="text-lg font-medium">Procesos</h2>
            <p className="mt-2 text-sm text-slate-600">
              Acá se van a listar los procesos guardados y su estado.
            </p>
            <div className="mt-4 rounded-md border border-dashed p-8 text-center text-sm text-slate-500">
              Todavía no hay procesos. Creá uno nuevo para empezar.
            </div>
          </section>
        )}

        {vista === 'nuevo' && (
          <section className="rounded-lg border bg-white p-6">
            <h2 className="text-lg font-medium">Nuevo proceso</h2>
            <p className="mt-2 text-sm text-slate-600">
              Cargá CVs en PDF, definí la vacante y las keywords obligatorias.
            </p>

            <div className="mt-6 grid gap-6">
              <label className="grid gap-2">
                <span className="text-sm font-medium">Nombre de la vacante</span>
                <input
                  className="rounded-md border px-3 py-2 text-sm"
                  placeholder="Ej: Analista de Laboratorio"
                />
              </label>

              <label className="grid gap-2">
                <span className="text-sm font-medium">Descripción / contexto del perfil</span>
                <textarea
                  className="min-h-28 rounded-md border px-3 py-2 text-sm"
                  placeholder="Describí el perfil ideal, tareas, experiencia esperada, idiomas, etc."
                />
              </label>

              <label className="grid gap-2">
                <span className="text-sm font-medium">Keywords obligatorias (separadas por coma)</span>
                <input
                  className="rounded-md border px-3 py-2 text-sm"
                  placeholder="Ej: python, sql, inglés"
                />
              </label>

              <label className="grid gap-2">
                <span className="text-sm font-medium">CVs (PDF)</span>
                <input
                  type="file"
                  accept="application/pdf"
                  multiple
                  className="rounded-md border px-3 py-2 text-sm"
                />
                <span className="text-xs text-slate-500">Podés cargar entre 1 y 200 PDFs.</span>
              </label>

              <div className="flex justify-end">
                <button className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800">
                  Crear y procesar
                </button>
              </div>
            </div>
          </section>
        )}

        {vista === 'resultados' && (
          <section className="rounded-lg border bg-white p-6">
            <h2 className="text-lg font-medium">Resultados</h2>
            <p className="mt-2 text-sm text-slate-600">
              Tabla de candidatos con clasificación, resumen y exportación a Excel.
            </p>
          </section>
        )}
      </main>
    </div>
  )
}

export default App
