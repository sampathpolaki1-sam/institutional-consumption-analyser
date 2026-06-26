import React, { useState, useEffect } from 'react'

export default function OrderForm({ API_BASE, institutions, products, categories, showToast, handleRefresh }) {
  // Form Header State
  const [selectedInst, setSelectedInst] = useState('')
  const [selectedCust, setSelectedCust] = useState('')
  const [orderDate, setOrderDate] = useState(new Date().toISOString().split('T')[0])
  const [remarks, setRemarks] = useState('')
  const [instCustomers, setInstCustomers] = useState([])

  // Form Items State
  const [items, setItems] = useState([
    { product_id: '', category_id: '', quantity: 1, unit_price: 0, tax: 0, line_total: 0 }
  ])

  // AI Assistant Sidebar State
  const [assistantLoading, setAssistantLoading] = useState(false)
  const [assistantData, setAssistantData] = useState(null)
  const [assistantProduct, setAssistantProduct] = useState('')

  // Track customer list for chosen institution
  useEffect(() => {
    if (selectedInst) {
      const inst = institutions.find(i => i.institution_id === parseInt(selectedInst))
      if (inst && inst.customers) {
        setInstCustomers(inst.customers)
        if (inst.customers.length > 0) {
          setSelectedCust(inst.customers[0].customer_id)
        } else {
          setSelectedCust('')
        }
      } else {
        setInstCustomers([])
        setSelectedCust('')
      }
    } else {
      setInstCustomers([])
      setSelectedCust('')
    }
  }, [selectedInst, institutions])

  // Handle Item Row changes
  const handleItemChange = (index, field, value) => {
    const updated = [...items]
    updated[index][field] = value

    if (field === 'category_id') {
      updated[index].product_id = '' // reset product if category changes
      updated[index].unit_price = 0
      updated[index].line_total = 0
    }

    if (field === 'product_id') {
      const prod = products.find(p => p.product_id === parseInt(value))
      if (prod) {
        updated[index].unit_price = prod.unit_price
        updated[index].tax = prod.tax || 0
        updated[index].line_total = updated[index].quantity * (prod.unit_price + (prod.tax || 0))
      } else {
        updated[index].unit_price = 0
        updated[index].tax = 0
        updated[index].line_total = 0
      }
    }

    if (field === 'quantity' || field === 'unit_price') {
      const qty = parseInt(updated[index].quantity) || 0
      const price = parseFloat(updated[index].unit_price) || 0
      const tax = parseFloat(updated[index].tax) || 0
      updated[index].line_total = qty * (price + tax)
    }

    setItems(updated)
  }

  const handleAddItem = () => {
    setItems([...items, { product_id: '', category_id: '', quantity: 1, unit_price: 0, tax: 0, line_total: 0 }])
  }

  const handleRemoveItem = (index) => {
    if (items.length > 1) {
      setItems(items.filter((_, idx) => idx !== index))
    }
  }

  const grandTotal = items.reduce((sum, item) => sum + (item.line_total || 0), 0)

  // Handle Order Save Form Submit
  const handleSaveOrder = (e) => {
    e.preventDefault()

    // Validations
    if (!selectedInst) {
      showToast("Error: Please select an institution.")
      return
    }
    if (!orderDate) {
      showToast("Error: Please select an order date.")
      return
    }

    const validItems = items.filter(it => it.product_id && it.quantity > 0)
    if (validItems.length === 0) {
      showToast("Error: Add at least one valid product item.")
      return
    }

    const payload = {
      institution_id: parseInt(selectedInst),
      customer_id: selectedCust ? parseInt(selectedCust) : null,
      order_date: orderDate,
      remarks,
      items: validItems.map(it => ({
        product_id: parseInt(it.product_id),
        quantity: parseInt(it.quantity),
        unit_price: parseFloat(it.unit_price)
      }))
    }

    fetch(`${API_BASE}/orders`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
      .then(res => res.json())
      .then(data => {
        if (data.success) {
          showToast(`Order #${data.data.order_id} saved successfully!`)
          
          // Populate the AI Assistant panel with the first item's prediction results automatically!
          if (data.data.processed_predictions && data.data.processed_predictions.length > 0) {
            const firstPred = data.data.processed_predictions[0]
            const targetProd = products.find(p => p.product_id === firstPred.product_id)
            setAssistantProduct(targetProd ? targetProd.product_name : 'Selected Product')
            setAssistantData(firstPred)
          }

          // Reset Form
          setSelectedInst('')
          setRemarks('')
          setItems([{ product_id: '', category_id: '', quantity: 1, unit_price: 0, tax: 0, line_total: 0 }])
          
          if (handleRefresh) handleRefresh()
        } else {
          showToast(`Error: ${data.message || 'Failed to save order'}`)
        }
      })
      .catch(err => {
        console.error("Error creating order:", err)
        showToast("Error connecting to server")
      })
  }

  // Handle manual consumption processing trigger
  const handleManualProcess = () => {
    if (!selectedInst) {
      showToast("Please select an institution first.")
      return
    }
    
    // Grab product from the first line item
    const firstItemProdId = items[0].product_id
    if (!firstItemProdId) {
      showToast("Please select a product in the first line item to analyze.")
      return
    }

    setAssistantLoading(true)
    fetch(`${API_BASE}/process-consumption`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        institution_id: parseInt(selectedInst),
        product_id: parseInt(firstItemProdId),
        current_date: orderDate
      })
    })
      .then(res => res.json())
      .then(data => {
        setAssistantLoading(false)
        if (data.success) {
          const targetProd = products.find(p => p.product_id === parseInt(firstItemProdId))
          setAssistantProduct(targetProd ? targetProd.product_name : 'Product')
          setAssistantData(data.data)
          showToast("Consumption analyzed successfully")
        } else {
          showToast(`Process failed: ${data.message}`)
        }
      })
      .catch(err => {
        setAssistantLoading(false)
        console.error(err)
        showToast("Error running analysis")
      })
  }

  return (
    <div className="form-layout">
      {/* Order Entry Form */}
      <div className="glass-card card-blue">
        <h3 style={{ marginBottom: '1.5rem' }}>Create Institutional Purchase Record</h3>
        
        <form onSubmit={handleSaveOrder}>
          <div className="form-grid">
            <div className="filter-group">
              <label className="filter-label">Institution Name *</label>
              <select 
                className="filter-control"
                value={selectedInst}
                onChange={(e) => setSelectedInst(e.target.value)}
                required
              >
                <option value="">-- Select Institution --</option>
                {institutions.map(inst => (
                  <option key={inst.institution_id} value={inst.institution_id}>
                    {inst.institution_name} ({inst.city})
                  </option>
                ))}
              </select>
            </div>

            <div className="filter-group">
              <label className="filter-label">Contact Customer / Persona</label>
              <select 
                className="filter-control"
                value={selectedCust}
                onChange={(e) => setSelectedCust(e.target.value)}
                disabled={!selectedInst}
              >
                <option value="">-- Select Contact --</option>
                {instCustomers.map(cust => (
                  <option key={cust.customer_id} value={cust.customer_id}>
                    {cust.customer_name} ({cust.designation})
                  </option>
                ))}
              </select>
            </div>

            <div className="filter-group">
              <label className="filter-label">Purchase Date *</label>
              <input 
                type="date"
                className="filter-control"
                value={orderDate}
                onChange={(e) => setOrderDate(e.target.value)}
                required
              />
            </div>

            <div className="filter-group form-group-full">
              <label className="filter-label">Order Notes / Remarks</label>
              <input 
                type="text"
                className="filter-control"
                placeholder="e.g. Monthly housekeeping replenishment"
                value={remarks}
                onChange={(e) => setRemarks(e.target.value)}
              />
            </div>
          </div>

          {/* Line Items Table */}
          <div className="form-items-title">
            <h4>Ordered Products Basket</h4>
            <button 
              type="button" 
              className="btn btn-primary" 
              onClick={handleAddItem}
              style={{ padding: '0.3rem 0.8rem', fontSize: '0.8rem' }}
            >
              + Add Product Row
            </button>
          </div>

          <div style={{ marginBottom: '1.5rem' }}>
            <div className="item-row" style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '0.4rem', marginBottom: '0.8rem', fontWeight: 'bold', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
              <span>Category</span>
              <span>Product (SKU)</span>
              <span>Quantity</span>
              <span>Unit Price</span>
              <span>Tax</span>
              <span></span>
            </div>

            {items.map((item, index) => {
              // Filter products matching this category
              const categoryProducts = products.filter(p => p.category_id === parseInt(item.category_id))

              return (
                <div className="item-row" key={index}>
                  <select 
                    className="filter-control"
                    value={item.category_id}
                    onChange={(e) => handleItemChange(index, 'category_id', e.target.value)}
                    required
                  >
                    <option value="">-- Category --</option>
                    {categories.map(cat => (
                      <option key={cat.category_id} value={cat.category_id}>
                        {cat.category_name}
                      </option>
                    ))}
                  </select>

                  <select 
                    className="filter-control"
                    value={item.product_id}
                    onChange={(e) => handleItemChange(index, 'product_id', e.target.value)}
                    disabled={!item.category_id}
                    required
                  >
                    <option value="">-- Select Product --</option>
                    {categoryProducts.map(p => (
                      <option key={p.product_id} value={p.product_id}>
                        {p.product_name}
                      </option>
                    ))}
                  </select>

                  <input 
                    type="number"
                    className="filter-control"
                    min="1"
                    value={item.quantity}
                    onChange={(e) => handleItemChange(index, 'quantity', e.target.value)}
                    required
                  />

                  <div className="filter-control" style={{ backgroundColor: 'transparent', border: 'none', display: 'flex', alignItems: 'center' }}>
                    ₹{parseFloat(item.unit_price || 0).toLocaleString()}
                  </div>

                  <div className="filter-control" style={{ backgroundColor: 'transparent', border: 'none', display: 'flex', alignItems: 'center' }}>
                    ₹{(parseFloat(item.tax || 0) * (parseInt(item.quantity) || 0)).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                  </div>

                  <button 
                    type="button" 
                    className="btn btn-danger"
                    onClick={() => handleRemoveItem(index)}
                    disabled={items.length === 1}
                    style={{ padding: '0.4rem', minWidth: '32px', height: '32px' }}
                  >
                    ✕
                  </button>
                </div>
              )
            })}
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid var(--border-color)', paddingTop: '1rem' }}>
            <div>
              <span style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Estimated Order Total:</span>
              <h3 style={{ fontSize: '1.6rem', color: 'var(--text-primary)', fontFamily: 'var(--font-display)', marginTop: '0.2rem' }}>
                ₹{grandTotal.toLocaleString()}
              </h3>
            </div>
            
            <div className="form-actions">
              <button type="submit" className="btn btn-primary" style={{ padding: '0.7rem 1.8rem' }}>
                Save Order & Process
              </button>
            </div>
          </div>
        </form>
      </div>

      {/* Workflow Assistant Sidebar Panel */}
      <div className="glass-card card-purple workflow-card" style={{ height: 'fit-content' }}>
        <div className="workflow-status-header">
          <div className="workflow-pulse-dot" />
          <h3 style={{ fontSize: '1.1rem' }}>AI / Rule-Based Assistant</h3>
        </div>

        {assistantLoading ? (
          <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-secondary)' }}>
            Processing consumption rates...
          </div>
        ) : !assistantData ? (
          <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
            <p style={{ marginBottom: '1rem' }}>The workflow assistant predicts reorder windows based on historical patterns.</p>
            <p style={{ marginBottom: '1.5rem' }}>Select an institution and click below to run an analysis before submitting, or simply save the order to view predictions here.</p>
            <button 
              type="button" 
              className="btn btn-primary" 
              style={{ width: '100%' }}
              onClick={handleManualProcess}
              disabled={!selectedInst || !items[0].product_id}
            >
              Analyze Input First
            </button>
          </div>
        ) : (
          <div>
            <div style={{ marginBottom: '1.2rem', paddingBottom: '0.5rem', borderBottom: '1px solid var(--border-color)' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>PRODUCT ANALYZED</span>
              <h4 style={{ color: 'var(--accent-blue)', fontSize: '1rem', marginTop: '0.2rem' }}>{assistantProduct}</h4>
            </div>

            <div className="workflow-metrics">
              <div className="workflow-metric-row">
                <span className="workflow-label">Monthly Average Usage</span>
                <span className="workflow-value">{Math.round(assistantData.monthly_usage)} Units</span>
              </div>
              <div className="workflow-metric-row">
                <span className="workflow-label">Usage Trend</span>
                <span className="workflow-value" style={
                  assistantData.usage_trend === 'INCREASING' ? { color: 'var(--color-success)' } :
                  assistantData.usage_trend === 'DECREASING' ? { color: 'var(--color-danger)' } : {}
                }>{assistantData.usage_trend}</span>
              </div>
              <div className="workflow-metric-row">
                <span className="workflow-label">Seasonal Demand Spike</span>
                <span className="workflow-value">{assistantData.seasonal_spike ? "Yes" : "No"}</span>
              </div>
              <div className="workflow-metric-row">
                <span className="workflow-label">Predicted Reorder Date</span>
                <span className="workflow-value">{assistantData.predicted_reorder_date}</span>
              </div>
              <div className="workflow-metric-row">
                <span className="workflow-label">Confidence Score</span>
                <span className="workflow-value">{Math.round(assistantData.confidence_score)}%</span>
              </div>
              <div className="workflow-metric-row">
                <span className="workflow-label">Risk Assessment</span>
                <span className={`status-badge status-${assistantData.risk_level.toLowerCase()}`}>
                  {assistantData.risk_level}
                </span>
              </div>
            </div>

            <div className="workflow-recommendation-box">
              "{assistantData.recommendation}"
            </div>

            <button 
              type="button" 
              className="btn btn-primary" 
              style={{ width: '100%', marginBottom: '0.5rem' }}
              onClick={handleManualProcess}
            >
              Re-run Process Engine
            </button>
            <button 
              type="button" 
              className="btn btn-ghost" 
              style={{ width: '100%', border: '1px solid var(--border-color)', color: 'var(--text-secondary)', background: 'transparent' }}
              onClick={() => setAssistantData(null)}
            >
              Clear Panel
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
