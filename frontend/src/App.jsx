import React, { useState, useEffect } from 'react'
import Dashboard from './components/Dashboard.jsx'
import OrderForm from './components/OrderForm.jsx'
import RecordDetail from './components/RecordDetail.jsx'
import Reports from './components/Reports.jsx'
import GangaMaxxSynergy from './components/GangaMaxxSynergy.jsx'
import ProductsCatalog from './components/ProductsCatalog.jsx'

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard')
  const [activePersona, setActivePersona] = useState('sales_admin')
  const [institutions, setInstitutions] = useState([])
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [selectedOrderId, setSelectedOrderId] = useState(null)
  const [refreshTrigger, setRefreshTrigger] = useState(0)
  const [toast, setToast] = useState({ message: '', visible: false })

  const API_BASE = `${window.location.origin}/api`

  // Fetch initial metadata
  useEffect(() => {
    fetch(`${API_BASE}/metadata`)
      .then(res => res.json())
      .then(data => {
        if (data.success) {
          setInstitutions(data.institutions)
          setProducts(data.products)
          setCategories(data.categories)
        }
      })
      .catch(err => console.error("Error loading metadata:", err))
  }, [refreshTrigger])

  const showToast = (message) => {
    setToast({ message, visible: true })
    setTimeout(() => {
      setToast({ message: '', visible: false })
    }, 4000)
  }

  const handleRefresh = () => {
    setRefreshTrigger(prev => prev + 1)
    showToast("Data refreshed successfully")
  }

  return (
    <div className="app-container">
      {/* Global Toast Notification */}
      {toast.visible && (
        <div className="toast">
          <span>✓</span> {toast.message}
        </div>
      )}

      {/* Main Header */}
      <header className="main-header">
        <div className="logo-section">
          <div className="logo-icon">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
            </svg>
          </div>
          <div>
            <h1 className="logo-text">Ganga Maxx</h1>
            <div className="logo-subtext">Consumption Analyzer</div>
          </div>
        </div>

        <div className="header-controls">
          <div className="persona-switcher">
            <span className="persona-label">Person:</span>
            <select 
              className="persona-select"
              value={activePersona}
              onChange={(e) => {
                setActivePersona(e.target.value)
                setActiveTab('dashboard')
                showToast(`Switched view to: ${e.target.value.replace('_', ' ').toUpperCase()}`)
                handleRefresh()
              }}
            >
              <option value="sales_admin">Sales Admin</option>
              <option value="facility_manager">Facility Manager</option>
              <option value="housekeeping_manager">Housekeeping Manager</option>
              <option value="dealer">Dealer / Distributor</option>
              <option value="warehouse_staff">Warehouse Staff</option>
              <option value="salesman">Salesman</option>
              <option value="delivery_coordinator">Delivery Coordinator</option>
              <option value="accounts_manager">Accounts Manager</option>
              <option value="compliance_admin">Compliance Admin</option>
            </select>
          </div>
        </div>
      </header>

      {/* Global Navigation */}
      <nav className="nav-bar">
        <button 
          className={`nav-item ${activeTab === 'dashboard' && !selectedOrderId ? 'active' : ''}`}
          onClick={() => { setSelectedOrderId(null); setActiveTab('dashboard') }}
        >
          Dashboard Overview
        </button>
        <button 
          className={`nav-item ${activeTab === 'new-order' && !selectedOrderId ? 'active' : ''}`}
          onClick={() => { setSelectedOrderId(null); setActiveTab('new-order') }}
        >
          New Order Portal
        </button>
        <button 
          className={`nav-item ${activeTab === 'records' && !selectedOrderId ? 'active' : ''}`}
          onClick={() => { setSelectedOrderId(null); setActiveTab('records') }}
        >
          All Purchase Records
        </button>
        <button 
          className={`nav-item ${activeTab === 'catalog' && !selectedOrderId ? 'active' : ''}`}
          onClick={() => { setSelectedOrderId(null); setActiveTab('catalog') }}
        >
          Products Catalog
        </button>
        <button 
          className={`nav-item ${activeTab === 'synergy' && !selectedOrderId ? 'active' : ''}`}
          onClick={() => { setSelectedOrderId(null); setActiveTab('synergy') }}
        >
          Ganga Maxx B2B Synergy
        </button>
      </nav>

      {/* Main Content Area */}
      <main className="app-content">
        {selectedOrderId ? (
          <RecordDetail 
            orderId={selectedOrderId} 
            onBack={() => setSelectedOrderId(null)} 
            API_BASE={API_BASE}
            showToast={showToast}
          />
        ) : (
          <>
            {activeTab === 'dashboard' && (
              <Dashboard 
                API_BASE={API_BASE} 
                activePersona={activePersona} 
                institutions={institutions} 
                products={products}
                categories={categories}
                onViewOrder={(id) => setSelectedOrderId(id)}
                refreshTrigger={refreshTrigger}
              />
            )}
            
            {activeTab === 'new-order' && (
              <OrderForm 
                API_BASE={API_BASE} 
                institutions={institutions} 
                products={products} 
                categories={categories}
                showToast={showToast}
                handleRefresh={handleRefresh}
              />
            )}

            {activeTab === 'records' && (
              <Dashboard 
                API_BASE={API_BASE} 
                activePersona={activePersona} 
                institutions={institutions} 
                products={products}
                categories={categories}
                onViewOrder={(id) => setSelectedOrderId(id)}
                refreshTrigger={refreshTrigger}
                initialShowTableOnly={true}
              />
            )}

            {activeTab === 'synergy' && (
              <GangaMaxxSynergy 
                API_BASE={API_BASE} 
                institutions={institutions} 
                products={products}
                categories={categories}
                handleRefresh={handleRefresh}
              />
            )}

            {activeTab === 'catalog' && (
              <ProductsCatalog 
                products={products} 
                categories={categories} 
                handleRefresh={handleRefresh}
              />
            )}
          </>
        )}
      </main>
    </div>
  )
}
