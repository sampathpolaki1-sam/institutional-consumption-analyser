import React, { useState, useEffect } from 'react'

export default function GangaMaxxSynergy({ API_BASE, institutions, products, categories }) {
  const [activePanel, setActivePanel] = useState('pitch')
  const [selectedAuditInst, setSelectedAuditInst] = useState('')
  const [activeSlide, setActiveSlide] = useState(0)
  const [depotForecast, setDepotForecast] = useState({
    central: { stock: 1500, demand: 850, status: 'STABLE' },
    secunderabad: { stock: 1200, demand: 1450, status: 'CRITICAL_SHORTAGE' }
  })
  
  // Interactive audit state
  const [auditResults, setAuditResults] = useState(null)

  const slides = [
    {
      title: "Ganga Maxx Sales Multiplier",
      subtitle: "Smart Cross-Selling & Average Order Value (AOV) Boost",
      icon: "📈",
      description: "Automatically matches institutional chemical orders with housekeeping accessories. For instance, when a customer purchases Floor Cleaner canister, the system automatically prompts the salesman to cross-sell color-coded heavy-duty mops, increasing AOV by an estimated 18-24%.",
      impact: "+22% AOV Target",
      statLabel: "Cross-Sell Conversion Rate",
      statValue: "34.5%"
    },
    {
      title: "Just-In-Time Depot Inventory",
      subtitle: "Mitigating Stockout & Overstock Risks",
      icon: "🏪",
      description: "Balances stock levels between Central Hyderabad (Hitec City) and Secunderabad depots. Proactively warns when upcoming institutional reorders (e.g. Apollo Hospitals or Tech Mahindra) will exceed depot capacity, allowing Ganga Maxx to reallocate inventory 10-15 days in advance.",
      impact: "-40% Holding Costs",
      statLabel: "Depot Stockout Instances",
      statValue: "0.0%"
    },
    {
      title: "B2B Account Churn Defense",
      subtitle: "Predictive Alerts on Declining Accounts",
      icon: "🛡️",
      description: "Detects subtle changes in order frequency and volume. When a long-term client like IIT Hyderabad begins to decrease their spray volume or stretch purchase intervals, the system issues a HIGH-priority alarm so sales executives can intervene before they switch suppliers.",
      impact: "95% Customer Retention",
      statLabel: "Average Churn Alert Lead Time",
      statValue: "18 Days"
    },
    {
      title: "Industrial Bearings Lifecycle",
      subtitle: "Continuous Contract Machine Projections",
      icon: "⚙️",
      description: "Designed specifically for Ganga Maxx's industrial components line. Predicts mechanical replacement intervals for manufacturing accounts like BHEL. Ensures Ganga Maxx is the sole supplier by offering replacements right as the wear-and-tear cycle completes.",
      impact: "Lock-In Supply Contracts",
      statLabel: "BHEL Replacement Accuracy",
      statValue: "92.0%"
    }
  ]

  // Run color-coded hygiene audit simulation for selected institution
  useEffect(() => {
    if (!selectedAuditInst) {
      setAuditResults(null)
      return
    }

    const inst = institutions.find(i => i.institution_id === parseInt(selectedAuditInst))
    if (!inst) return

    // Define simulation logic based on institution name/type
    let score = 50
    let purchased = []
    let gaps = []
    let crossSellLead = ''

    if (inst.institution_name.includes("Apollo")) {
      score = 75
      purchased = [
        { name: "Floor Cleaner Liquid 5L", code: "Blue (General Floor Care)", icon: "🔵" },
        { name: "Hand Sanitizer Gel 5L", code: "Yellow (Washroom/Clinical)", icon: "🟡" },
        { name: "Premium Liquid Hand Soap 5L", code: "Yellow (Washroom/Hygiene)", icon: "🟡" }
      ]
      gaps = [
        { name: "Heavy Duty Mop (Blue Handle)", code: "Blue (General Areas Cross-sell)", cost: 420 },
        { name: "Heavy Duty Mop (Yellow Handle)", code: "Yellow (Clinical Cross-sell)", cost: 420 },
        { name: "Color-Coded Microfiber (Red - Restrooms)", code: "Red (Washroom Sanitization)", cost: 180 }
      ]
      crossSellLead = "Apollo Hospitals orders high volumes of sanitizers but has never bought Red Restroom Microfibers or Yellow Mops. Recommend pitching a 'Hospital Hygiene Color-Coding Protocol Bundle' on the next visit."
    } else if (inst.institution_name.includes("Novotel")) {
      score = 80
      purchased = [
        { name: "Premium Liquid Hand Soap 5L", code: "Blue (Guest Areas)", icon: "🔵" },
        { name: "Floor Cleaner Liquid 5L", code: "Blue (Lobby/Rooms)", icon: "🔵" }
      ]
      gaps = [
        { name: "Heavy Duty Mop & Handle (Blue)", code: "Blue (Guest Area Maintenance)", cost: 420 },
        { name: "Color-Coded Microfiber (Green - Kitchens)", code: "Green (Restaurant Kitchens)", cost: 150 }
      ]
      crossSellLead = "Novotel Hitec City runs fine-dining kitchens but lacks Green Food-Preparation Microfibers. Pitch food-safety sanitation tools immediately to hospitality managers."
    } else if (inst.institution_name.includes("School") || inst.institution_name.includes("Public")) {
      score = 40
      purchased = [
        { name: "Toilet Paper Rolls (48 Pack)", code: "Red (Washrooms)", icon: "🔴" }
      ]
      gaps = [
        { name: "Premium Liquid Hand Soap 5L", code: "Yellow (Restroom Hand Hygiene)", cost: 320 },
        { name: "Floor Cleaner Liquid 5L", code: "Blue (Classroom Floors)", cost: 450 },
        { name: "Color-Coded Microfiber (Blue - General Classrooms)", code: "Blue (General Areas)", cost: 150 }
      ]
      crossSellLead = "Hyderabad Public School has an alarmingly low alignment score (40%). They buy paper goods but have zero floor care or soap logs. Immediate opportunity to pitch hand washing soap canisters and general room cleaners."
    } else if (inst.institution_name.includes("Tech Mahindra")) {
      score = 90
      purchased = [
        { name: "Copier Paper A4 Bundle", code: "Office Stationery", icon: "📄" },
        { name: "Lever Arch File Folders", code: "Office Stationery", icon: "📁" }
      ]
      gaps = [
        { name: "Premium Liquid Hand Soap 5L", code: "Yellow (Office Washrooms)", cost: 320 },
        { name: "Floor Cleaner Liquid 5L", code: "Blue (Office Floors)", cost: 450 }
      ]
      crossSellLead = "Tech Mahindra SEZ is highly aligned on office stationery. However, they procure their hygiene products elsewhere. Pitch Ganga Maxx 'Corporate Facility Hygiene Package' to unlock the rest of the account value."
    } else {
      score = 60
      purchased = [
        { name: "Floor Cleaner Liquid 5L", code: "Blue (General Floors)", icon: "🔵" }
      ]
      gaps = [
        { name: "Heavy Duty Mop & Handle", code: "General Floor Equipment", cost: 420 },
        { name: "Office Stationery Kit", code: "Office Administration", cost: 850 }
      ]
      crossSellLead = "Standard partner. Recommend sending a catalog showing color-coded hygiene plans and corporate stationery bundles."
    }

    setAuditResults({ score, purchased, gaps, crossSellLead })

  }, [selectedAuditInst, institutions])

  return (
    <div className="synergy-container">
      {/* 1. Synergy Section Header */}
      <div className="detail-header" style={{ marginBottom: '1.5rem' }}>
        <div>
          <h2>Ganga Maxx B2B Synergy Center</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
            Tailored dashboard demonstrating why this platform is extremely useful for Ganga Maxx Marketplace.
          </p>
        </div>
        
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button className="btn" onClick={() => window.print()}>
            🖨️ Export Corporate Pitch
          </button>
        </div>
      </div>

      {/* 2. Synergy Navigation Tabs */}
      <div className="nav-bar" style={{ marginBottom: '1.5rem', background: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)', padding: '0.4rem' }}>
        <button 
          className={`nav-item ${activePanel === 'pitch' ? 'active' : ''}`}
          onClick={() => setActivePanel('pitch')}
          style={{ flex: 1, textAlign: 'center', padding: '0.6rem' }}
        >
          Value Presentation Deck
        </button>
        <button 
          className={`nav-item ${activePanel === 'hygiene-audit' ? 'active' : ''}`}
          onClick={() => setActivePanel('hygiene-audit')}
          style={{ flex: 1, textAlign: 'center', padding: '0.6rem' }}
        >
          Color-Code Hygiene Audit
        </button>
        <button 
          className={`nav-item ${activePanel === 'depot-logistics' ? 'active' : ''}`}
          onClick={() => setActivePanel('depot-logistics')}
          style={{ flex: 1, textAlign: 'center', padding: '0.6rem' }}
        >
          Depot Supply Planner
        </button>
        <button 
          className={`nav-item ${activePanel === 'industrial-bearings' ? 'active' : ''}`}
          onClick={() => setActivePanel('industrial-bearings')}
          style={{ flex: 1, textAlign: 'center', padding: '0.6rem' }}
        >
          Industrial Bearings Forecast
        </button>
      </div>

      {/* 3. Panel Content Switch */}
      <div className="panel-content">
        
        {/* PANEL A: PITCH DECK */}
        {activePanel === 'pitch' && (
          <div className="dashboard-grid" style={{ gridTemplateColumns: '1.2fr 0.8fr', gap: '1.5rem' }}>
            {/* Interactive Slideshow */}
            <div className="glass-card card-purple" style={{ display: 'flex', flexDirection: 'column', minHeight: '350px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 'bold' }}>
                  SLIDE {activeSlide + 1} OF {slides.length}
                </span>
                <span className="status-badge status-active" style={{ fontSize: '0.75rem' }}>
                  {slides[activeSlide].impact}
                </span>
              </div>

              <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', marginBottom: '1rem' }}>
                <span style={{ fontSize: '2.5rem' }}>{slides[activeSlide].icon}</span>
                <div>
                  <h3 style={{ fontSize: '1.4rem' }}>{slides[activeSlide].title}</h3>
                  <p style={{ color: 'var(--accent-purple)', fontSize: '0.85rem', fontWeight: 600 }}>
                    {slides[activeSlide].subtitle}
                  </p>
                </div>
              </div>

              <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '2rem', flexGrow: 1 }}>
                {slides[activeSlide].description}
              </p>

              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 'auto', borderTop: '1px solid var(--border-color)', paddingTop: '1rem' }}>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  {slides.map((_, idx) => (
                    <button 
                      key={idx}
                      onClick={() => setActiveSlide(idx)}
                      style={{ 
                        width: '10px', 
                        height: '10px', 
                        borderRadius: '50%', 
                        border: 'none', 
                        background: idx === activeSlide ? 'var(--accent-purple)' : 'var(--border-color)',
                        cursor: 'pointer' 
                      }}
                    />
                  ))}
                </div>

                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <button 
                    className="btn" 
                    disabled={activeSlide === 0} 
                    onClick={() => setActiveSlide(prev => prev - 1)}
                    style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
                  >
                    ◀ Prev
                  </button>
                  <button 
                    className="btn btn-primary" 
                    disabled={activeSlide === slides.length - 1} 
                    onClick={() => setActiveSlide(prev => prev + 1)}
                    style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
                  >
                    Next ▶
                  </button>
                </div>
              </div>
            </div>

            {/* Value Dashboard */}
            <div className="glass-card card-blue" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
              <div>
                <h3 style={{ marginBottom: '0.5rem' }}>Ganga Maxx Dashboard ROI</h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.8rem', marginBottom: '1.5rem' }}>
                  Real-time metrics indicating software business performance.
                </p>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                  <div style={{ background: 'var(--bg-primary)', padding: '1rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-color)' }}>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                      {slides[activeSlide].statLabel}
                    </div>
                    <div style={{ fontSize: '1.8rem', fontFamily: 'var(--font-display)', fontWeight: 'bold', color: 'var(--accent-blue)', marginTop: '0.2rem' }}>
                      {slides[activeSlide].statValue}
                    </div>
                  </div>

                  <div style={{ background: 'var(--bg-primary)', padding: '1rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-color)' }}>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                      Ganga Maxx Core Advantage
                    </div>
                    <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginTop: '0.4rem' }}>
                      {activeSlide === 0 && "Correlates cleaners and brushes to stop multi-supplier leakages."}
                      {activeSlide === 1 && "Automatically links Hitec City & Secunderabad stock limits."}
                      {activeSlide === 2 && "Red-flag warning indicators alert sales staff before account is lost."}
                      {activeSlide === 3 && "Saves field technician dispatch timing for regular industrial bearing replacements."}
                    </div>
                  </div>
                </div>
              </div>

              <div style={{ marginTop: '1.5rem', background: 'hsla(142, 76%, 45%, 0.08)', border: '1px dashed var(--color-success)', padding: '1rem', borderRadius: 'var(--radius-sm)', color: 'var(--color-success)', fontSize: '0.85rem', display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <span>🛡️</span>
                <span><strong>Target Achieved:</strong> Integration of Ganga Maxx wholesale database completed successfully.</span>
              </div>
            </div>
          </div>
        )}

        {/* PANEL B: HYGIENE COLOR AUDIT */}
        {activePanel === 'hygiene-audit' && (
          <div className="glass-card card-blue">
            <h3 style={{ marginBottom: '0.5rem' }}>B2B Color-Coding Alignment Auditor</h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginBottom: '1.5rem' }}>
              Select a corporate or institutional partner to audit their color-coding alignment and generate instant cross-selling leads.
            </p>

            <div style={{ display: 'grid', gridTemplateColumns: '0.8fr 1.2fr', gap: '2rem' }}>
              {/* Selector */}
              <div>
                <label className="filter-label" style={{ marginBottom: '0.5rem', display: 'block' }}>Select Institution</label>
                <select 
                  className="filter-control" 
                  value={selectedAuditInst}
                  onChange={(e) => setSelectedAuditInst(e.target.value)}
                  style={{ width: '100%', marginBottom: '1.5rem' }}
                >
                  <option value="">-- Choose Account --</option>
                  {institutions.map(inst => (
                    <option key={inst.institution_id} value={inst.institution_id}>
                      {inst.institution_name} ({inst.institution_type})
                    </option>
                  ))}
                </select>

                {auditResults && (
                  <div style={{ background: 'var(--bg-primary)', padding: '1.2rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)', textAlign: 'center' }}>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', uppercase: true }}>ALIGNMENT SCORE</div>
                    <div style={{ fontSize: '3rem', fontFamily: 'var(--font-display)', fontWeight: 'bold', margin: '0.5rem 0', color: auditResults.score >= 70 ? 'var(--color-success)' : auditResults.score >= 50 ? 'var(--color-warning)' : 'var(--color-danger)' }}>
                      {auditResults.score}%
                    </div>
                    <div className="progress-bar-container" style={{ width: '100%', height: '8px', background: 'var(--border-color)', borderRadius: 'var(--radius-pill)', overflow: 'hidden' }}>
                      <div style={{ width: `${auditResults.score}%`, height: '100%', backgroundColor: auditResults.score >= 70 ? 'var(--color-success)' : auditResults.score >= 50 ? 'var(--color-warning)' : 'var(--color-danger)' }} />
                    </div>
                  </div>
                )}
              </div>

              {/* Audit Results */}
              <div>
                {!auditResults ? (
                  <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', border: '1px dashed var(--border-color)', borderRadius: 'var(--radius-md)', padding: '3rem', color: 'var(--text-muted)' }}>
                    Please select an institution on the left to review cross-selling and alignment scores.
                  </div>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                    
                    {/* Purchased items */}
                    <div>
                      <h4 style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginBottom: '0.6rem' }}>ACTIVE ORDERED HYGIENE LOGS</h4>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                        {auditResults.purchased.map((p, idx) => (
                          <div key={idx} style={{ display: 'flex', gap: '0.4rem', alignItems: 'center', background: 'var(--accent-blue-glow)', border: '1px solid var(--accent-blue)', color: 'var(--text-primary)', padding: '0.4rem 0.8rem', borderRadius: 'var(--radius-sm)', fontSize: '0.8rem' }}>
                            <span>{p.icon}</span>
                            <span><strong>{p.name}</strong> ({p.code})</span>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Gap analysis */}
                    <div>
                      <h4 style={{ fontSize: '0.9rem', color: 'var(--color-warning)', marginBottom: '0.6rem' }}>IDENTIFIED ACCESSORY CROSS-SELLING GAPS</h4>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                        {auditResults.gaps.map((g, idx) => (
                          <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'var(--bg-primary)', border: '1px solid var(--border-color)', padding: '0.6rem 1rem', borderRadius: 'var(--radius-sm)', fontSize: '0.85rem' }}>
                            <div>
                              <strong>{g.name}</strong>
                              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{g.code}</div>
                            </div>
                            <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                              <span style={{ fontFamily: 'var(--font-display)', fontWeight: 600 }}>₹{g.cost}</span>
                              <button 
                                className="btn btn-primary" 
                                style={{ padding: '0.2rem 0.6rem', fontSize: '0.7rem' }}
                                onClick={() => alert(`Creating quick lead for sales staff: Pitch ${g.name} to this account.`)}
                              >
                                Create Lead
                              </button>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Strategy Advice */}
                    <div style={{ background: 'var(--bg-primary)', borderLeft: '4px solid var(--accent-purple)', padding: '1rem', borderRadius: 'var(--radius-sm)' }}>
                      <h4 style={{ fontSize: '0.85rem', color: 'var(--accent-purple)', textTransform: 'uppercase', marginBottom: '0.2rem' }}>SALESMAN ACTION STRATEGY</h4>
                      <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                        {auditResults.crossSellLead}
                      </p>
                    </div>

                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* PANEL C: DEPOT LOGISTICS */}
        {activePanel === 'depot-logistics' && (
          <div className="dashboard-grid" style={{ gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
            
            {/* Depot 1: Central Hyderabad */}
            <div className="glass-card card-blue">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.2rem' }}>
                <div>
                  <h3>Central Hyderabad Warehouse</h3>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.8rem' }}>Hitec City, Hyderabad Depot</p>
                </div>
                <span className="status-badge status-active">STABLE SUPPLY</span>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem' }}>
                  <span style={{ color: 'var(--text-secondary)' }}>Physical Stock Available:</span>
                  <span style={{ fontWeight: 'bold' }}>1,500 units</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem' }}>
                  <span style={{ color: 'var(--text-secondary)' }}>Predicted 15-Day Demand:</span>
                  <span style={{ color: 'var(--accent-blue)', fontWeight: 'bold' }}>850 units</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem' }}>
                  <span style={{ color: 'var(--text-secondary)' }}>Safety Stock Buffer:</span>
                  <span style={{ color: 'var(--color-success)', fontWeight: 'bold' }}>+650 units (Surplus)</span>
                </div>
              </div>

              <div style={{ background: 'var(--bg-primary)', padding: '0.8rem 1rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-color)', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                <strong>Clients Covered:</strong> Apollo Hospitals, Novotel Hitec City, Tech Mahindra, GMR Facility Services.
              </div>
            </div>

            {/* Depot 2: Secunderabad Logistics */}
            <div className="glass-card card-danger">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.2rem' }}>
                <div>
                  <h3>Secunderabad Logistics Depot</h3>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.8rem' }}>Monda Market, Secunderabad Depot</p>
                </div>
                <span className="status-badge status-danger">STOCKOUT RISK</span>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem' }}>
                  <span style={{ color: 'var(--text-secondary)' }}>Physical Stock Available:</span>
                  <span style={{ fontWeight: 'bold' }}>1,200 units</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem' }}>
                  <span style={{ color: 'var(--text-secondary)' }}>Predicted 15-Day Demand:</span>
                  <span style={{ color: 'var(--color-danger)', fontWeight: 'bold' }}>1,450 units</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem' }}>
                  <span style={{ color: 'var(--text-secondary)' }}>Depot Allocation Balance:</span>
                  <span style={{ color: 'var(--color-danger)', fontWeight: 'bold' }}>-250 units (Deficit)</span>
                </div>
              </div>

              <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
                <button 
                  className="btn btn-primary" 
                  style={{ flex: 1, padding: '0.5rem', fontSize: '0.75rem' }}
                  onClick={() => {
                    alert("Initiating inter-depot stock transfer: Re-routing 250 units of Floor Cleaners and Tissues from Central Hyd to Secunderabad Depot.")
                    setDepotForecast({
                      central: { stock: 1250, demand: 850, status: 'STABLE' },
                      secunderabad: { stock: 1450, demand: 1450, status: 'STABLE' }
                    })
                  }}
                >
                  🚚 Transfer Stock (250 Units)
                </button>
              </div>

              <div style={{ background: 'var(--bg-primary)', padding: '0.8rem 1rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-color)', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                <strong>Clients Covered:</strong> Hyderabad Public School, Bharat Heavy Electricals Ltd (BHEL), Premier Distributors.
              </div>
            </div>

          </div>
        )}

        {/* PANEL D: INDUSTRIAL BEARINGS FORECAST */}
        {activePanel === 'industrial-bearings' && (
          <div className="glass-card card-purple">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.2rem' }}>
              <div>
                <h3>Bharat Heavy Electricals Ltd (BHEL) - Bearings Replacement forecast</h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
                  Mechanical operating cycle forecaster predicting wear and replacement dates for ball bearing procurement.
                </p>
              </div>
              <span className="status-badge status-warning" style={{ animation: 'pulse 2s infinite' }}>ENGAGEMENT WINDOW OPEN</span>
            </div>

            <div className="table-wrapper">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Component Name</th>
                    <th>Model SKU</th>
                    <th>Last Replacement Date</th>
                    <th>Average Operating Cycle</th>
                    <th>Days Until Next Replacement</th>
                    <th>Confidence</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td><strong>Deep Groove Ball Bearing 6200-2RS</strong></td>
                    <td style={{ fontFamily: 'monospace' }}>SKU-BEAR-DG6200</td>
                    <td>10 days ago (2026-06-05)</td>
                    <td>60 Days (Heavy load machinery)</td>
                    <td style={{ color: 'var(--color-success)', fontWeight: 'bold' }}>50 Days Remaining</td>
                    <td>92%</td>
                    <td>
                      <button className="btn" style={{ padding: '0.3rem 0.6rem', fontSize: '0.75rem' }} disabled>
                        Sufficient Stock
                      </button>
                    </td>
                  </tr>
                  <tr style={{ background: 'hsla(38, 92%, 50%, 0.08)' }}>
                    <td><strong>Angular Contact Bearing 7205-B</strong></td>
                    <td style={{ fontFamily: 'monospace' }}>SKU-BEAR-AC7205</td>
                    <td>70 days ago (2026-04-06)</td>
                    <td>80 Days (High RPM spindle)</td>
                    <td style={{ color: 'var(--color-warning)', fontWeight: 'bold' }}>10 Days Remaining</td>
                    <td>88%</td>
                    <td>
                      <button 
                        className="btn btn-primary" 
                        style={{ padding: '0.3rem 0.6rem', fontSize: '0.75rem' }}
                        onClick={() => alert("Quick Quotation generated! Proactively emailing Nageshwara Rao (Procurement Officer) for Angular Contact Bearing replacement purchase order.")}
                      >
                        ⚡ Pitch Replacement
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div style={{ marginTop: '1.5rem', background: 'var(--bg-primary)', borderLeft: '4px solid var(--color-warning)', padding: '1rem', borderRadius: 'var(--radius-sm)', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
              <strong>Industrial Lifecycle Logic:</strong> Unlike hygiene chemicals, bearings consumption is based on operating hours rather than occupancy rates. The Rule-Based engine detects the 60 to 80-day installation interval for BHEL and flags the accounts automatically.
            </div>
          </div>
        )}

      </div>
    </div>
  )
}
