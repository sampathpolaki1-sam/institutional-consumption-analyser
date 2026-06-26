import React, { useState } from 'react'

export default function ProductsCatalog({ products, categories }) {
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedCat, setSelectedCat] = useState('')

  // Filter products
  const filteredProducts = products.filter(p => {
    const matchesSearch = p.product_name.toLowerCase().includes(searchTerm.toLowerCase()) || 
                          p.sku_code.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesCat = selectedCat ? p.category_id === parseInt(selectedCat) : true
    return matchesSearch && matchesCat
  })

  return (
    <div className="catalog-container">
      <div className="dashboard-header">
        <h2>Products Catalog</h2>
        <p className="subtitle">Browse all available products, pricing, and taxes</p>
      </div>

      <div className="filter-bar">
        <div className="filter-group">
          <label className="filter-label">Search</label>
          <input 
            type="text" 
            className="filter-control" 
            placeholder="Search by name or SKU..." 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        <div className="filter-group">
          <label className="filter-label">Category Filter</label>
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
      </div>

      <div className="catalog-grid">
        {filteredProducts.map(prod => (
          <div className="catalog-card" key={prod.product_id}>
            <div className="catalog-card-header">
              <span className="sku-badge">{prod.sku_code}</span>
              <span className="category-badge">{prod.category_name}</span>
            </div>
            <h3 className="product-title">{prod.product_name}</h3>
            <p className="brand-name">Brand: <strong>{prod.brand_name || 'N/A'}</strong></p>
            
            <div className="price-section">
              <div className="price-box">
                <span className="price-label">Unit Price</span>
                <span className="price-value">₹{prod.unit_price.toLocaleString(undefined, { minimumFractionDigits: 2 })}</span>
              </div>
              <div className="price-box">
                <span className="price-label">Tax Included</span>
                <span className="price-value" style={{ color: 'var(--accent-purple)' }}>
                  ₹{prod.tax.toLocaleString(undefined, { minimumFractionDigits: 2 })}
                </span>
              </div>
            </div>

            <div className="product-meta">
              <span>Min Stock: {prod.minimum_stock_level}</span>
              <span>Unit: {prod.unit_of_measure}</span>
            </div>
          </div>
        ))}
        {filteredProducts.length === 0 && (
          <div className="no-data">No products found matching your criteria.</div>
        )}
      </div>
    </div>
  )
}
