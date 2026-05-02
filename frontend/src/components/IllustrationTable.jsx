const fmt = (val) =>
  val == null
    ? '—'
    : '₹' + Number(val).toLocaleString('en-IN', { minimumFractionDigits: 0, maximumFractionDigits: 0 })

const COLUMNS = [
  { key: 'year',                      label: 'Year',            format: (v) => v },
  { key: 'age',                       label: 'Age',             format: (v) => v },
  { key: 'annual_premium',            label: 'Annual Premium',  format: fmt },
  { key: 'total_premium_paid',        label: 'Total Premium Paid', format: fmt },
  { key: 'simple_reversionary_bonus', label: 'Annual Bonus',    format: fmt },
  { key: 'total_bonus_accrued',       label: 'Total Bonus',     format: fmt },
  { key: 'death_benefit',             label: 'Death Benefit',   format: fmt },
  { key: 'guaranteed_surrender_value',label: 'GSV',             format: fmt },
  { key: 'special_surrender_value',   label: 'SSV',             format: fmt },
  { key: 'maturity_benefit',          label: 'Maturity Benefit',format: fmt },
]

export default function IllustrationTable({ rows = [] }) {
  if (!rows.length) return null

  return (
    <div className="table-wrapper animate-fadeUp">
      <table>
        <thead>
          <tr>
            {COLUMNS.map((col) => (
              <th key={col.key}>{col.label}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.year}>
              {COLUMNS.map((col) => (
                <td key={col.key}>{col.format(row[col.key])}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
