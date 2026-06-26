import React, { useState, useEffect } from 'react'

export default function Dashboard({ 
  API_BASE, 
  activePersona, 
  institutions, 
  products, 
  categories, 
  onViewOrder,
  refreshTrigger,
  initialShowTableOnly = false,
  initialShowAlertsOnly = false
}) {
  // Filters
  const [selectedInst, setSelectedInst] = useState('')
  const [selectedCat, setSelectedCat] = useState('')
  const [selectedStatus, setSelectedStatus] = useState('')
  const [fromDate, setFromDate] = useState('')
  const [toDate, setToDate] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  
  // Modal State for Summary Cards
  const [selectedCardModal, setSelectedCardModal] = useState(null)
  
  // Modal State for Institution Details
  const [selectedInstitutionModal, setSelectedInstitutionModal] = useState(null)

  // Data
  const [stats, setStats] = useState({
    total_institutions: 0,
    active_customers: 0,
    monthly_orders: 0,
    reorder_alerts: 0,
    high_risk_accounts: 0,
    consumption_summary: {},
    monthly_usage_trend: []
  })
  const [orders, setOrders] = useState([])
  const [alerts, setAlerts] = useState([])
  const [customers, setCustomers] = useState([])
  const [loading, setLoading] = useState(true)

  // Fetch Dashboard Analytics
  const fetchDashboardData = () => {
    setLoading(true)
    let queryParams = []
    if (selectedInst) queryParams.push(`institution_id=${selectedInst}`)
    if (selectedCat) queryParams.push(`category_id=${selectedCat}`)
    if (fromDate) queryParams.push(`from_date=${fromDate}`)
    if (toDate) queryParams.push(`to_date=${toDate}`)

    const qs = queryParams.length > 0 ? `?${queryParams.join('&')}` : ''

    // 1. Fetch Stats
    fetch(`${API_BASE}/dashboard${qs}`)
      .then(res => res.json())
      .then(data => {
        if (data.success) setStats(data.data)
      })
      .catch(err => console.error("Error loading dashboard stats:", err))

    // 2. Fetch Orders
    let orderParams = [`limit=30`]
    if (selectedInst) orderParams.push(`institution_id=${selectedInst}`)
    if (selectedStatus) orderParams.push(`status=${selectedStatus}`)
    if (searchQuery) orderParams.push(`search=${searchQuery}`)
    
    const oQs = orderParams.length > 0 ? `?${orderParams.join('&')}` : ''
    
    fetch(`${API_BASE}/records${oQs}`)
      .then(res => res.json())
      .then(data => {
        if (data.success) setOrders(data.data)
        setLoading(false)
      })
      .catch(err => {
        console.error("Error loading orders:", err)
        setLoading(false)
      })

    // 3. Fetch Alerts
    fetch(`${API_BASE}/alerts`)
      .then(res => res.json())
      .then(data => {
        if (data.success) setAlerts(data.data)
      })
      .catch(err => console.error("Error loading alerts:", err))

    // 4. Fetch Customers
    let custParams = []
    if (selectedInst) custParams.push(`institution_id=${selectedInst}`)
    const custQs = custParams.length > 0 ? `?${custParams.join('&')}` : ''
    fetch(`${API_BASE}/customers${custQs}`)
      .then(res => res.json())
      .then(data => {
        if (data.success) setCustomers(data.data)
      })
      .catch(err => console.error("Error loading customers:", err))
  }

  useEffect(() => {
    fetchDashboardData()
  }, [selectedInst, selectedCat, selectedStatus, refreshTrigger])

  const handleApplyFilters = (e) => {
    e.preventDefault()
    fetchDashboardData()
  }

  const handleSearchSubmit = (e) => {
    e.preventDefault()
    fetchDashboardData()
  }

  // Calculate SVG Pie Chart segments
  const renderPieChart = () => {
    const summary = stats.consumption_summary || {}
    const keys = Object.keys(summary)
    const values = Object.values(summary)
    const total = values.reduce((a, b) => a + b, 0)

    if (total === 0) {
      return <div style={{ color: 'var(--text-muted)' }}>No category data available</div>
    }

    let accumulatedPercentage = 0
    const colors = [
      'var(--accent-blue)', 
      'var(--accent-purple)', 
      'var(--color-success)', 
      'var(--color-warning)'
    ]

    return (
      <div className="pie-chart-wrapper">
        <svg className="pie-chart-svg" viewBox="0 0 42 42">
          {keys.map((key, idx) => {
            const val = summary[key]
            const percentage = (val / total) * 100
            const strokeDash = `${percentage} ${100 - percentage}`
            const strokeOffset = 100 - accumulatedPercentage + 25 // 25 is to adjust start to top
            accumulatedPercentage += percentage

            return (
              <circle
                key={key}
                className="pie-segment"
                cx="21"
                cy="21"
                r="15.91549430918954"
                stroke={colors[idx % colors.length]}
                strokeDasharray={strokeDash}
                strokeDashoffset={strokeOffset}
              />
            )
          })}
        </svg>
        
        <div className="chart-legend">
          {keys.map((key, idx) => (
            <div className="legend-item" key={key}>
              <div 
                className="legend-dot" 
                style={{ backgroundColor: colors[idx % colors.length] }}
              />
              <span>{key}: {summary[key]} units ({Math.round((summary[key] / total) * 100)}%)</span>
            </div>
          ))}
        </div>
      </div>
    )
  }

  // Render SVG bars for trend line
  const maxTrendVal = stats.monthly_usage_trend.length > 0 
    ? Math.max(...stats.monthly_usage_trend.map(t => t.quantity), 1) 
    : 1

  return (
    <div>
      {/* 1. Dashboard Title & Quick Insights (Persona Customized) */}
      <div style={{ marginBottom: '1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h2 style={{ fontSize: '1.8rem' }}>
            {initialShowTableOnly ? "Purchase Records Directory" : 
             initialShowAlertsOnly ? "Active Sales Team Alerts" : 
             "B2B Consumption Intelligence Dashboard"}
          </h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
            {activePersona === 'sales_admin' && "Logged in as Sales Admin — Monitoring account health, churn risks, and reorder cycles."}
            {activePersona === 'facility_manager' && "Logged in as Facility Manager — Monitoring institutional stock levels and usage forecasts."}
            {activePersona === 'housekeeping_manager' && "Logged in as Housekeeping Manager — Reviewing category usage efficiency and stock statuses."}
            {activePersona === 'dealer' && "Logged in as Dealer — Tracking recurring bulk supply cycles and optimization triggers."}
            {activePersona === 'warehouse_staff' && "Logged in as Warehouse Staff — Preparing batches for imminent predicted order dates."}
            {activePersona === 'salesman' && "Logged in as Salesman — Acting on high priority reorder alarms to secure customer accounts."}
          </p>
        </div>
        
        {!initialShowTableOnly && !initialShowAlertsOnly && (
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <button className="btn btn-primary" onClick={() => {
              // Simple CSV export of Dashboard summary stats
              let csv = "data:text/csv;charset=utf-8,Category,Quantity\n"
              Object.entries(stats.consumption_summary || {}).forEach(([k, v]) => {
                csv += `"${k}",${v}\n`
              })
              const link = document.createElement("a")
              link.setAttribute("href", encodeURI(csv))
              link.setAttribute("download", "Dashboard_Summary.csv")
              document.body.appendChild(link)
              link.click()
              document.body.removeChild(link)
            }}>
              📥 Export CSV
            </button>
            <button className="btn" onClick={() => window.print()}>
              🖨️ Export PDF
            </button>
          </div>
        )}
      </div>

      {/* 2. KPI Metrics Grid (Hidden when viewing alerts list only) */}
      {!initialShowAlertsOnly && !initialShowTableOnly && (
        <div className="summary-grid">
          <div 
            className="glass-card summary-card card-blue"
            style={{ cursor: 'pointer' }}
            onClick={() => setSelectedCardModal({ title: 'Total Institutions', type: 'institutions' })}
          >
            <div className="summary-header">
              <span className="summary-title">Total Institutions</span>
              <div className="summary-icon-wrapper">🏢</div>
            </div>
            <div className="summary-value">{stats.total_institutions}</div>
            <div className="summary-footer">Active Ganga Maxx partners</div>
          </div>

          <div 
            className="glass-card summary-card card-purple"
            style={{ cursor: 'pointer' }}
            onClick={() => setSelectedCardModal({ title: 'Active Contacts', type: 'contacts' })}
          >
            <div className="summary-header">
              <span className="summary-title">Active Contacts</span>
              <div className="summary-icon-wrapper">👤</div>
            </div>
            <div className="summary-value">{stats.active_customers}</div>
            <div className="summary-footer">Designated managers</div>
          </div>

          <div 
            className="glass-card summary-card card-success"
            style={{ cursor: 'pointer' }}
            onClick={() => setSelectedCardModal({ title: 'Monthly Orders', type: 'orders' })}
          >
            <div className="summary-header">
              <span className="summary-title">Monthly Orders</span>
              <div className="summary-icon-wrapper">🛒</div>
            </div>
            <div className="summary-value">{stats.monthly_orders}</div>
            <div className="summary-footer">
              <span className="trend-up">↑ 12%</span> vs last month
            </div>
          </div>

          <div 
            className="glass-card summary-card card-warning"
            style={{ cursor: 'pointer' }}
            onClick={() => setSelectedCardModal({ title: 'Reorder Alerts', type: 'alerts' })}
          >
            <div className="summary-header">
              <span className="summary-title">Reorder Alerts</span>
              <div className="summary-icon-wrapper">⚠️</div>
            </div>
            <div className="summary-value">{stats.reorder_alerts}</div>
            <div className="summary-footer" style={{ color: 'var(--color-warning)' }}>
              Open sales leads pending
            </div>
          </div>

          {/* Sales Persona specific card */}
          {['sales_admin', 'salesman', 'accounts_manager'].includes(activePersona) && (
            <div 
              className="glass-card summary-card card-danger"
              style={{ cursor: 'pointer' }}
              onClick={() => setSelectedCardModal({ title: 'High Risk Accounts', type: 'risk' })}
            >
              <div className="summary-header">
                <span className="summary-title">High Risk Accounts</span>
                <div className="summary-icon-wrapper">🚨</div>
              </div>
              <div className="summary-value">{stats.high_risk_accounts}</div>
              <div className="summary-footer" style={{ color: 'var(--color-danger)' }}>
                Declining customer accounts
              </div>
            </div>
          )}
        </div>
      )}

      {/* 3. Filter Bar */}
      <form onSubmit={handleApplyFilters} className="filters-bar">
        <div className="filter-group">
          <label className="filter-label">Institution</label>
          <select 
            className="filter-control" 
            value={selectedInst} 
            onChange={(e) => setSelectedInst(e.target.value)}
          >
            <option value="">All Institutions</option>
            {institutions.map(inst => (
              <option key={inst.institution_id} value={inst.institution_id}>
                {inst.institution_name}
              </option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label">Product Category</label>
          <select 
            className="filter-control" 
            value={selectedCat} 
            onChange={(e) => setSelectedCat(e.target.value)}
          >
            <option value="">All Categories</option>
            {categories.map(cat => (
              <option key={cat.category_id} value={cat.category_id}>
                {cat.category_name}
              </option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label">Status</label>
          <select 
            className="filter-control" 
            value={selectedStatus} 
            onChange={(e) => setSelectedStatus(e.target.value)}
          >
            <option value="">All Statuses</option>
            <option value="PLACED">Placed</option>
            <option value="DELIVERED">Delivered</option>
            <option value="CANCELLED">Cancelled</option>
          </select>
        </div>

        <div className="filter-group" style={{ minWidth: '130px' }}>
          <label className="filter-label">From Date</label>
          <input 
            type="date" 
            className="filter-control"
            value={fromDate}
            onChange={(e) => setFromDate(e.target.value)}
          />
        </div>

        <div className="filter-group" style={{ minWidth: '130px' }}>
          <label className="filter-label">To Date</label>
          <input 
            type="date" 
            className="filter-control"
            value={toDate}
            onChange={(e) => setToDate(e.target.value)}
          />
        </div>

        <div className="filter-actions">
          <button type="submit" className="btn btn-primary">
            Apply Filters
          </button>
          <button 
            type="button" 
            className="btn" 
            onClick={() => {
              setSelectedInst('')
              setSelectedCat('')
              setSelectedStatus('')
              setFromDate('')
              setToDate('')
              setSearchQuery('')
            }}
          >
            Reset
          </button>
        </div>
      </form>

      {/* 4. Dashboard Charts and Alerts Row */}
      {!initialShowTableOnly && (
        <div className="dashboard-grid" style={initialShowAlertsOnly ? { gridTemplateColumns: '1fr' } : {}}>
          {/* Charts section (hidden if alerts tab only) */}
          {!initialShowAlertsOnly && (
            <div className="glass-card card-purple">
              <h3 style={{ marginBottom: '1rem' }}>Hygiene Consumption Analysis</h3>
              
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
                <div>
                  <h4 style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                    MONTHLY QUANTITY CONSUMED (UNITS)
                  </h4>
                  <div className="chart-container">
                    {stats.monthly_usage_trend.length === 0 ? (
                      <div style={{ color: 'var(--text-muted)', margin: 'auto' }}>No trend data found</div>
                    ) : (
                      stats.monthly_usage_trend.map(t => (
                        <div className="chart-bar-wrapper" key={t.month}>
                          <div 
                            className="chart-bar" 
                            style={{ height: `${(t.quantity / maxTrendVal) * 160}px` }}
                          >
                            <span className="chart-bar-tooltip">{t.quantity} Units</span>
                          </div>
                          <span className="chart-label">{t.month}</span>
                        </div>
                      ))
                    )}
                  </div>
                </div>

                <div>
                  <h4 style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                    CATEGORY CONSUMPTION RATIO
                  </h4>
                  {renderPieChart()}
                </div>
              </div>
            </div>
          )}

          {/* Priority Alerts section */}
          <div className="glass-card card-warning alerts-card">
            <h3 style={{ marginBottom: '1rem' }}>Priority Sales Notifications</h3>
            <div className="alerts-list">
              {alerts.length === 0 ? (
                <div style={{ color: 'var(--text-muted)', textAlign: 'center', padding: '2rem' }}>
                  No active sales alerts. All institutional inventories are currently stable.
                </div>
              ) : (
                alerts.map(alert => (
                  <div 
                    className={`alert-item alert-${alert.priority_level ? alert.priority_level.toLowerCase() : 'low'}`}
                    key={alert.alert_id}
                  >
                    <div className="alert-meta">
                      <span className={`alert-badge badge-${alert.priority_level ? alert.priority_level.toLowerCase() : 'low'}`}>
                        {alert.priority_level}
                      </span>
                      <span className="alert-time">
                        {alert.created_at ? alert.created_at.split('T')[0] : ''}
                      </span>
                    </div>
                    <div className="alert-message">{alert.alert_message}</div>
                    <div className="alert-institution">🏢 {alert.institution_name}</div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* 5. Purchase Records Table */}
      {!initialShowAlertsOnly && (
        <div className="glass-card card-blue" style={{ marginTop: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h3>Institutional Order Registry</h3>
            <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '0.5rem' }}>
              <input 
                type="text" 
                className="input-control" 
                placeholder="Search institution..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                style={{ width: '220px', padding: '0.4rem 0.8rem' }}
              />
              <button type="submit" className="btn btn-primary" style={{ padding: '0.4rem 1rem' }}>
                Search
              </button>
            </form>
          </div>

          <div className="table-wrapper">
            {loading ? (
              <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-secondary)' }}>
                Loading records...
              </div>
            ) : orders.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
                No order records matched the active filters.
              </div>
            ) : (
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Order ID</th>
                    <th>Institution</th>
                    <th>Date</th>
                    <th>Order Summary</th>
                    <th>Total Amount</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map(order => (
                    <tr key={order.order_id}>
                      <td style={{ fontFamily: 'var(--font-display)', fontWeight: 'bold' }}>
                        #{order.order_id}
                      </td>
                      <td>
                        <button 
                          className="btn-ghost" 
                          style={{ 
                            padding: '0', 
                            border: 'none', 
                            color: 'var(--accent-blue)', 
                            textDecoration: 'underline', 
                            cursor: 'pointer',
                            fontSize: '0.9rem'
                          }}
                          onClick={() => {
                            const instDetails = institutions.find(i => i.institution_id === order.institution_id);
                            if(instDetails) setSelectedInstitutionModal(instDetails);
                          }}
                        >
                          {order.institution_name}
                        </button>
                      </td>
                      <td>{order.order_date}</td>
                      <td style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                        {order.items_summary ? order.items_summary.map((it, idx) => (
                          <span key={idx}>
                            {it.product_name} ({it.quantity})
                            {idx < order.items_summary.length - 1 ? ', ' : ''}
                          </span>
                        )) : 'No items'}
                      </td>
                      <td style={{ fontFamily: 'var(--font-display)', fontWeight: 600 }}>
                        ₹{order.total_amount ? order.total_amount.toLocaleString() : '0'}
                      </td>
                      <td>
                        <span className={`status-badge status-${order.order_status.toLowerCase()}`}>
                          {order.order_status}
                        </span>
                      </td>
                      <td>
                        <button 
                          className="btn" 
                          style={{ padding: '0.3rem 0.8rem', fontSize: '0.75rem' }}
                          onClick={() => onViewOrder(order.order_id)}
                        >
                          View Profile
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      )}
      {/* Modal for Institution Details */}
      {selectedInstitutionModal && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, 
          backgroundColor: 'rgba(0,0,0,0.7)', zIndex: 1000, 
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          backdropFilter: 'blur(5px)'
        }}>
          <div className="glass-card" style={{ width: '90%', maxWidth: '500px', display: 'flex', flexDirection: 'column' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem' }}>
              <h3 style={{ margin: 0 }}>Institution Details</h3>
              <button className="btn btn-ghost" onClick={() => setSelectedInstitutionModal(null)} style={{ padding: '0.2rem 0.6rem' }}>✕</button>
            </div>
            
            <div style={{ padding: '1rem 0' }}>
              <h4 style={{ color: 'var(--accent-blue)', marginBottom: '0.5rem', fontSize: '1.2rem' }}>
                {selectedInstitutionModal.institution_name}
              </h4>
              <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
                {selectedInstitutionModal.institution_type}
              </p>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Contact Person</div>
                  <div style={{ fontWeight: '500' }}>{selectedInstitutionModal.contact_person || 'N/A'}</div>
                </div>
                <div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Phone</div>
                  <div style={{ fontWeight: '500' }}>{selectedInstitutionModal.phone || 'N/A'}</div>
                </div>
                <div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Email</div>
                  <div style={{ fontWeight: '500' }}>{selectedInstitutionModal.email || 'N/A'}</div>
                </div>
                <div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Location</div>
                  <div style={{ fontWeight: '500' }}>{selectedInstitutionModal.city}, {selectedInstitutionModal.state}</div>
                </div>
              </div>
              
              <div style={{ marginTop: '1.5rem' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Address</div>
                <div style={{ fontWeight: '500' }}>{selectedInstitutionModal.address || 'N/A'} - {selectedInstitutionModal.pincode}</div>
              </div>
            </div>

            <div style={{ marginTop: '1rem', borderTop: '1px solid var(--border-color)', paddingTop: '1rem', textAlign: 'right' }}>
              <button className="btn" onClick={() => setSelectedInstitutionModal(null)}>Close</button>
            </div>
          </div>
        </div>
      )}

      {/* Modal for Summary Cards */}
      {selectedCardModal && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, 
          backgroundColor: 'rgba(0,0,0,0.7)', zIndex: 1000, 
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          backdropFilter: 'blur(5px)'
        }}>
          <div className="glass-card" style={{ width: '90%', maxWidth: '600px', maxHeight: '80vh', display: 'flex', flexDirection: 'column' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem' }}>
              <h3 style={{ margin: 0 }}>{selectedCardModal.title}</h3>
              <button className="btn btn-ghost" onClick={() => setSelectedCardModal(null)} style={{ padding: '0.2rem 0.6rem' }}>✕</button>
            </div>
            <div style={{ overflowY: 'auto', paddingRight: '0.5rem', flex: 1 }}>
              {selectedCardModal.type === 'institutions' && (
                <ul style={{ listStyleType: 'none', padding: 0 }}>
                  {institutions.map(inst => (
                    <li 
                      key={inst.institution_id} 
                      className="modal-list-item"
                      style={{ padding: '0.75rem', borderBottom: '1px solid var(--border-color)', cursor: 'pointer', transition: 'background-color 0.2s' }}
                      onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'var(--bg-secondary)'}
                      onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
                      onClick={() => {
                        const instDetails = institutions.find(i => i.institution_id === inst.institution_id);
                        if(instDetails) setSelectedInstitutionModal(instDetails);
                        setSelectedCardModal(null)
                      }}
                    >
                      <strong>{inst.institution_name}</strong> - {inst.city}, {inst.state}
                    </li>
                  ))}
                </ul>
              )}
              {selectedCardModal.type === 'contacts' && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  <div style={{ padding: '1rem', textAlign: 'center', color: 'var(--text-secondary)', borderBottom: '1px solid var(--border-color)', marginBottom: '0.5rem' }}>
                    Active database contains {stats.active_customers} verified contacts across all partnered institutions.
                  </div>
                  <ul style={{ listStyleType: 'none', padding: 0 }}>
                    {customers.map(cust => (
                      <li 
                        key={cust.customer_id} 
                        style={{ padding: '0.75rem', borderBottom: '1px solid var(--border-color)', display: 'flex', flexDirection: 'column', gap: '0.25rem' }}
                      >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                          <strong style={{ color: 'var(--accent-blue)' }}>{cust.customer_name}</strong>
                          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{cust.institution_name}</span>
                        </div>
                        <div style={{ fontSize: '0.85rem' }}>{cust.designation || 'Staff'}</div>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', display: 'flex', gap: '1rem', marginTop: '0.25rem' }}>
                          <span>📧 {cust.email || 'N/A'}</span>
                          <span>📞 {cust.phone || 'N/A'}</span>
                        </div>
                      </li>
                    ))}
                    {customers.length === 0 && <li style={{ padding: '1rem', textAlign: 'center' }}>No contacts found.</li>}
                  </ul>
                </div>
              )}
              {selectedCardModal.type === 'orders' && (
                <ul style={{ listStyleType: 'none', padding: 0 }}>
                  {orders.slice(0, 10).map(ord => (
                    <li 
                      key={ord.order_id} 
                      style={{ padding: '0.75rem', borderBottom: '1px solid var(--border-color)', cursor: 'pointer', transition: 'background-color 0.2s' }}
                      onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'var(--bg-secondary)'}
                      onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
                      onClick={() => {
                        onViewOrder(ord.order_id)
                        setSelectedCardModal(null)
                      }}
                    >
                      Order #{ord.order_id} - <span className={`status-badge status-${ord.order_status.toLowerCase()}`}>{ord.order_status}</span> - ₹{ord.total_amount.toLocaleString()}
                    </li>
                  ))}
                  {orders.length === 0 && <li style={{ padding: '1rem' }}>No recent orders.</li>}
                </ul>
              )}
              {selectedCardModal.type === 'alerts' && (
                <div className="alerts-list">
                  {alerts.map(al => (
                    <div key={al.alert_id} className={`alert-item alert-${al.priority_level.toLowerCase()}`} style={{ marginBottom: '0.5rem' }}>
                      <div className="alert-message">{al.alert_message}</div>
                    </div>
                  ))}
                  {alerts.length === 0 && <div style={{ padding: '1rem' }}>No pending alerts.</div>}
                </div>
              )}
              {selectedCardModal.type === 'risk' && (
                <div className="alerts-list">
                  {alerts.filter(a => a.priority_level === 'HIGH').map(al => (
                    <div key={al.alert_id} className={`alert-item alert-high`} style={{ marginBottom: '0.5rem' }}>
                      <div className="alert-message">{al.alert_message}</div>
                    </div>
                  ))}
                  {alerts.filter(a => a.priority_level === 'HIGH').length === 0 && <div style={{ padding: '1rem' }}>No high-risk accounts currently detected.</div>}
                </div>
              )}
            </div>
            <div style={{ marginTop: '1rem', borderTop: '1px solid var(--border-color)', paddingTop: '1rem', textAlign: 'right' }}>
              <button className="btn" onClick={() => setSelectedCardModal(null)}>Close</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
