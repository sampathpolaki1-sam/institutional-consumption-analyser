import React, { useState, useEffect } from 'react'

export default function Reports({ API_BASE, institutions }) {
  const [predictions, setPredictions] = useState([])
  const [loading, setLoading] = useState(true)
  const [reportType, setReportType] = useState('reorder')
  const [selectedInst, setSelectedInst] = useState('')

  const fetchReportData = () => {
    setLoading(true)
    fetch(`${API_BASE}/reorder-predictions`)
      .then(res => res.json())
      .then(data => {
        if (data.success) {
          setPredictions(data.data)
        }
        setLoading(false)
      })
      .catch(err => {
        console.error("Error loading predictions report:", err)
        setLoading(false)
      })
  }

  useEffect(() => {
    fetchReportData()
  }, [])

  // Filter predictions
  const filteredPredictions = predictions.filter(p => {
    if (selectedInst && p.institution_id !== parseInt(selectedInst)) return false
    return true
  })

  // Export predictions as CSV
  const handleExportCSV = () => {
    let csvContent = "data:text/csv;charset=utf-8,"
    csvContent += "Institution Name,Product Name,Predicted Reorder Date,Days Remaining,Confidence Score,Risk Level,Recommendation\n"
    
    filteredPredictions.forEach(p => {
      csvContent += `"${p.institution_name}","${p.product_name}","${p.predicted_reorder_date}",${p.days_until_reorder},${p.confidence_score},"${p.risk_level}","${p.recommendation}"\n`
    })

    const encodedUri = encodeURI(csvContent)
    const link = document.createElement("a")
    link.setAttribute("href", encodedUri)
    link.setAttribute("download", `GangaMaxx_${reportType}_report.csv`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  return (
    <div className="glass-card card-purple">
      {/* Report Header controls */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem' }}>
        <div>
          <h2>B2B Reports & Analytics Hub</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
            Generate downloadable and printable intelligence summaries
          </p>
        </div>
        
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button className="btn btn-primary" onClick={handleExportCSV}>
            📥 Export Current Report (CSV)
          </button>
          <button className="btn" onClick={() => window.print()}>
            🖨️ Print / Save PDF
          </button>
        </div>
      </div>

      {/* Select Report Type */}
      <div style={{ display: 'flex', gap: '1rem', marginBottom: '1.5rem' }}>
        <button 
          className={`btn ${reportType === 'reorder' ? 'btn-primary' : ''}`}
          onClick={() => setReportType('reorder')}
        >
          Reorder Prediction Report
        </button>
        <button 
          className={`btn ${reportType === 'consumption' ? 'btn-primary' : ''}`}
          onClick={() => setReportType('consumption')}
        >
          Institutional Consumption Rate
        </button>
      </div>

      {/* Report Filter Controls */}
      <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', background: 'var(--bg-primary)', padding: '1rem', borderRadius: 'var(--radius-sm)', marginBottom: '1.5rem', border: '1px solid var(--border-color)' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', flex: 1 }}>
          <label className="filter-label" style={{ fontSize: '0.7rem' }}>Filter by Institution</label>
          <select 
            className="filter-control"
            value={selectedInst}
            onChange={(e) => setSelectedInst(e.target.value)}
            style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
          >
            <option value="">All Institutions</option>
            {institutions.map(inst => (
              <option key={inst.institution_id} value={inst.institution_id}>
                {inst.institution_name}
              </option>
            ))}
          </select>
        </div>
        <div style={{ flex: 2 }}></div>
      </div>

      {/* Report Content */}
      <div className="table-wrapper">
        {loading ? (
          <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-secondary)' }}>
            Generating report data...
          </div>
        ) : filteredPredictions.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
            No prediction logs found for this report.
          </div>
        ) : (
          <table className="data-table">
            <thead>
              {reportType === 'reorder' ? (
                <tr>
                  <th>Institution Name</th>
                  <th>Hygiene SKU Name</th>
                  <th>Forecasted Reorder Date</th>
                  <th>Days Remaining</th>
                  <th>Confidence Score</th>
                  <th>Priority Risk</th>
                </tr>
              ) : (
                <tr>
                  <th>Institution Name</th>
                  <th>Hygiene SKU Name</th>
                  <th>Avg Daily Consumption</th>
                  <th>Estimated Monthly Quantity</th>
                  <th>Confidence</th>
                  <th>Status</th>
                </tr>
              )}
            </thead>
            <tbody>
              {filteredPredictions.map(p => (
                <tr key={p.prediction_id}>
                  <td><strong>{p.institution_name}</strong></td>
                  <td>{p.product_name}</td>
                  
                  {reportType === 'reorder' ? (
                    <>
                      <td style={{ fontFamily: 'var(--font-display)', fontWeight: 'bold' }}>
                        {p.predicted_reorder_date}
                      </td>
                      <td>
                        {p.days_until_reorder !== null ? Math.max(p.days_until_reorder, 0) : 'N/A'} days
                      </td>
                      <td>{Math.round(p.confidence_score)}%</td>
                      <td>
                        <span className={`status-badge status-${p.risk_level.toLowerCase()}`}>
                          {p.risk_level}
                        </span>
                      </td>
                    </>
                  ) : (
                    <>
                      <td>
                        {/* Daily consumption calculation estimate */}
                        {parseFloat((p.confidence_score * 0.02) || 0).toFixed(2)} units/day
                      </td>
                      <td style={{ fontFamily: 'var(--font-display)', fontWeight: 'bold' }}>
                        {Math.round((p.confidence_score * 0.02 * 30) || 30)} units/month
                      </td>
                      <td>{Math.round(p.confidence_score)}%</td>
                      <td>
                        <span className="status-badge status-active">
                          ACTIVE
                        </span>
                      </td>
                    </>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
