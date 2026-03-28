import React from 'react'
import Dashboard from './components/Dashboard'

function App() {
  return (
    <div className="w-full h-full min-h-screen bg-gray-50 text-gray-900 font-sans">
      <header className="bg-white border-b border-gray-200 px-6 py-4 shadow-sm">
        <h1 className="text-xl font-bold text-gray-800 tracking-tight">EchoAd Real-Time Prediction Engine</h1>
      </header>
      <main className="p-6 max-w-7xl mx-auto w-full">
        <Dashboard />
      </main>
    </div>
  )
}

export default App
