import React, { useState, useEffect } from 'react'

export default function RecordDetail({ orderId, onBack, API_BASE, showToast }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [contacting, setContacting] = useState(false)
  const [aiInsights, setAiInsights] = useState([])

  // Fetch AI Insights
  useEffect(() => {
    if (data) {
      fetch(`${API_BASE}/insights/${data.institution.institution_id}`)
        .then(res => res.json())
        .then(resData => {
          if (resData.success) {
            setAiInsights(resData.data.insights || [])
          }
        })
        .catch(err => console.error("Error loading insights:", err))
    }
  }, [data])

  const fetchDetailData = () => {
    setLoading(true)
    fetch(`${API_BASE}/records/${orderId}`)
      .then(res => res.json())
      .then(resData => {
        if (resData.success) {
          setData(resData.data)
        } else {
          showToast(`Error: ${resData.message}`)
        }
        setLoading(false)
      })
      .catch(err => {
        console.error("Error fetching detail:", err)
        showToast("Error loading profile details")
        setLoading(false)
      })
  }

  useEffect(() => {
    fetchDetailData()
  }, [orderId])

  // Call simulator trigger
  const handleContactCustomer = () => {
    if (!data) return
    const contact = data.institution.contact_person || 'Manager'
    const phone = data.institution.phone || 'N/A'
    
    setContacting(true)
    showToast(`Dialing ${contact} at ${phone}...`)
    
    setTimeout(() => {
      setContacting(false)
      showToast(`Activity Logged: Contacted ${contact} regarding reorder opportunity.`)
    }, 2500)
  }

  // Trigger recalculation trigger
  const handleRecalculate = (productId) => {
    if (!data) return
    showToast("Re-running process engine...")
    fetch(`${API_BASE}/process-consumption`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        institution_id: data.institution.institution_id,
        product_id: productId
      })
    })
      .then(res => res.json())
      .then(resData => {
        if (resData.success) {
          showToast("Analysis updated successfully!")
          fetchDetailData() // Reload
        } else {
          showToast(`Error: ${resData.message}`)
        }
      })
      .catch(err => {
        console.error(err)
        showToast("Calculation failed")
      })
  }

  // Trigger CSV export of detail view
  const handleExportCSV = () => {
    if (!data) return
    let csvContent = "data:text/csv;charset=utf-8,"
    csvContent += "Institution Name,Contact Person,Email,Location\n"
    csvContent += `"${data.institution.institution_name}","${data.institution.contact_person}","${data.institution.email}","${data.institution.location}"\n\n`
    
    csvContent += "Product Name,SKU,Quantity,Unit Price,Line Total,Predicted Reorder Date,Risk\n"
    data.items.forEach(it => {
      const predDate = it.reorder_prediction ? it.reorder_prediction.predicted_date : 'N/A'
      const risk = it.reorder_prediction ? it.reorder_prediction.risk_level : 'N/A'
      csvContent += `"${it.product_name}","${it.sku_code}",${it.quantity},${it.unit_price},${it.line_total},"${predDate}","${risk}"\n`
    })

    const encodedUri = encodeURI(csvContent)
    const link = document.createElement("a")
    link.setAttribute("href", encodedUri)
    link.setAttribute("download", `${data.institution.institution_name.replace(/\s+/g, '_')}_profile.csv`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    showToast("CSV file exported successfully")
  }

  if (loading) {
    return <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-secondary)' }}>Loading profile details...</div>
  }

  if (!data) {
    return (
      <div className="glass-card card-danger" style={{ textAlign: 'center', padding: '3rem' }}>
        <h3>Error: Profile not found</h3>
        <button className="btn" onClick={onBack} style={{ marginTop: '1.5rem' }}>Back to Dashboard</button>
      </div>
    )
  }

  // Find predictions and insights
  const firstItem = data.items[0] || {}
  const activePred = firstItem.reorder_prediction || {}
  const activeAnal = firstItem.consumption_analysis || {}

  return (
    <div>
      {/* 1. Header controls */}
      <div className="detail-header">
        <div>
          <button className="btn" onClick={onBack} style={{ marginBottom: '1rem' }}>
            ← Back to Dashboard
          </button>
          <h2>{data.institution.institution_name}</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
            B2B Partner Profile & Consumption History
          </p>
        </div>

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button className="btn btn-primary" onClick={handleExportCSV}>
            📥 Export CSV Data
          </button>
          <button className="btn" onClick={() => window.print()}>
            🖨️ Print Profile (PDF)
          </button>
        </div>
      </div>

      {/* 2. Demographics and Forecast row */}
      <div className="detail-layout">
        {/* Institution Info Card */}
        <div className="glass-card card-blue">
          <h3 style={{ marginBottom: '1.2rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem' }}>
            Demographics & Contact Details
          </h3>
          
          <div className="detail-metadata">
            <div className="detail-row">
              <span className="detail-label">Institution Type</span>
              <span className="detail-value">{data.institution.institution_type}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Account Status</span>
              <span className="detail-value">
                <span className="status-badge status-active">
                  {data.institution.status}
                </span>
              </span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Contact Person</span>
              <span className="detail-value">{data.institution.contact_person}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Designation</span>
              <span className="detail-value">
                {data.customer ? data.customer.designation : 'Procurement Manager'}
              </span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Email Address</span>
              <span className="detail-value">{data.institution.email}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Phone Number</span>
              <span className="detail-value">{data.institution.phone}</span>
            </div>
            <div className="detail-row" style={{ gridColumn: 'span 2' }}>
              <span className="detail-label">Delivery Location / Address</span>
              <span className="detail-value">
                {data.institution.address}, {data.institution.location}
              </span>
            </div>
          </div>
        </div>

        {/* Prediction Display Card */}
        <div className="glass-card prediction-card">
          <h3 style={{ marginBottom: '0.5rem' }}>Reorder Prediction Summary</h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.8rem', marginBottom: '1.2rem' }}>
            Forecast calculated for product: <span style={{ color: 'var(--accent-blue)', fontWeight: 600 }}>{firstItem.product_name}</span>
          </p>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', alignItems: 'center', gap: '1.5rem', marginBottom: '1rem' }}>
            <div className="countdown-metric">
              <div className="countdown-value">
                {activePred && activePred.days_remaining !== undefined && activePred.days_remaining !== null 
                  ? Math.max(activePred.days_remaining, 0) 
                  : '30'}
              </div>
              <div className="countdown-label">Days Remaining</div>
            </div>

            <div className="detail-metadata" style={{ gap: '0.8rem' }}>
              <div className="detail-row">
                <span className="detail-label">Predicted Date</span>
                <span className="detail-value" style={{ fontWeight: 'bold' }}>
                  {activePred.predicted_date || 'N/A'}
                </span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Confidence Score</span>
                <span className="detail-value">{Math.round(activePred.confidence_score || 60)}%</span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Priority Level</span>
                <span className="detail-value">
                  <span className={`status-badge status-${activePred.risk_level ? activePred.risk_level.toLowerCase() : 'low'}`}>
                    {activePred.risk_level || 'LOW'}
                  </span>
                </span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Usage Trend</span>
                <span className="detail-value">{activeAnal.trend || 'STABLE'}</span>
              </div>
            </div>
          </div>

          <div className="workflow-recommendation-box" style={{ margin: '0 0 1.2rem 0' }}>
            "{activePred.recommendation || 'No prediction generated yet.'}"
          </div>

          <div style={{ display: 'flex', gap: '0.5rem', marginTop: 'auto' }}>
            <button 
              className="btn btn-success" 
              style={{ flex: 1, padding: '0.65rem' }} 
              onClick={handleContactCustomer}
              disabled={contacting}
            >
              {contacting ? "📞 Dialing..." : "📞 Contact Customer"}
            </button>
            <button 
              className="btn" 
              style={{ padding: '0.65rem' }} 
              onClick={() => handleRecalculate(firstItem.product_id)}
            >
              🔄 Recalculate
            </button>
          </div>
        </div>
      </div>

      {/* 3. Items and Insights Grid */}
      <div className="dashboard-grid">
        {/* Order Items List */}
        <div className="glass-card card-blue">
          <h3 style={{ marginBottom: '1rem' }}>Items in Current Purchase Order</h3>
          
          <table className="data-table">
            <thead>
              <tr>
                <th>Product SKU</th>
                <th>Quantity</th>
                <th>Unit Price</th>
                <th>Subtotal</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map(item => (
                <tr key={item.product_id}>
                  <td>
                    <div><strong>{item.product_name}</strong></div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{item.sku_code}</div>
                  </td>
                  <td>{item.quantity}</td>
                  <td>₹{item.unit_price.toLocaleString()}</td>
                  <td style={{ fontFamily: 'var(--font-display)', fontWeight: 600 }}>
                    ₹{item.line_total.toLocaleString()}
                  </td>
                  <td>
                    <button 
                      className="btn" 
                      style={{ padding: '0.25rem 0.50rem', fontSize: '0.7rem' }}
                      onClick={() => handleRecalculate(item.product_id)}
                    >
                      Process
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* AI Insights panel */}
        <div className="glass-card card-purple">
          <h3 style={{ marginBottom: '1rem' }}>AI Insights & Recommendations</h3>
          <div className="insights-list">
            {aiInsights.length === 0 ? (
              <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem', padding: '1rem', textAlign: 'center' }}>
                No insights cached. Click 'Recalculate' to evaluate B2B recommendations.
              </div>
            ) : (
              aiInsights.map((insight, idx) => (
                <div className="insight-bullet-item" key={idx}>
                  {insight}
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
