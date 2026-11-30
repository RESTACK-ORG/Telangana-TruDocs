import { useCallback, useEffect, useState } from 'react'
import SelectLoading from '../../components/common/SelectLoading.jsx'
import StatusMessage from '../../components/common/StatusMessage.jsx'
import LoaderModal from '../../components/common/LoaderModal.jsx'
import DocumentResult from '../../components/common/DocumentResult.jsx'
import { loadRegDocDistricts, loadRegDocOffices, newRegDocCaptcha, regDocPdf } from '../../utils/api.js'
import { useRequest } from '../../utils/useRequest.js'

const THIS_YEAR = new Date().getFullYear()

// A farm-land document registered on Dharani or Bhu Bharati, by its number, year and office.
// The visitor types the portal's picture (trudocs-state SKILL.md §7): each picture comes with its
// own portal session and is good for one try, so a new one loads after every search.
export default function RegDocumentView() {
  const request = useRequest()
  const [slot, setSlot] = useState(null)  // the search card's foot, where the result's line goes
  const { result, busy, error, cancel, fail, reset } = request
  const [districts, setDistricts] = useState({ loading: true, list: [] })
  const [district, setDistrict] = useState('')
  const [offices, setOffices] = useState({ loading: false, list: [] })
  const [office, setOffice] = useState('')
  const [docNo, setDocNo] = useState('')
  const [year, setYear] = useState('')
  const [picture, setPicture] = useState({ loading: true, sessionId: '', src: '', error: '' })
  const [answer, setAnswer] = useState('')

  const fetchPicture = useCallback(() => newRegDocCaptcha()
    .then((c) => setPicture({ loading: false, sessionId: c.session_id, src: `data:${c.captcha_mime};base64,${c.captcha_b64}`, error: '' }))
    .catch((err) => setPicture({ loading: false, sessionId: '', src: '', error: err.message })), [])

  function newPicture() {
    setPicture((p) => ({ ...p, loading: true, error: '' }))
    setAnswer('')
    fetchPicture()
  }

  useEffect(() => {  // the first picture: state already says "loading"
    loadRegDocDistricts()
      .then((list) => setDistricts({ loading: false, list }))
      .catch((err) => { setDistricts({ loading: false, list: [] }); fail(err.message) })
    fetchPicture()
  }, [fail, fetchPicture])

  function onDistrict(value) {
    setDistrict(value)
    setOffice('')
    reset()
    if (!value) { setOffices({ loading: false, list: [] }); return }
    setOffices({ loading: true, list: [] })
    loadRegDocOffices(value)
      .then((list) => setOffices({ loading: false, list }))
      .catch((err) => { setOffices({ loading: false, list: [] }); fail(err.message) })
  }

  function submit(e) {
    e.preventDefault()
    if (!docNo) { fail('Please enter the document number.'); return }
    if (year.length !== 4 || Number(year) > THIS_YEAR) { fail('Please enter the year the document was registered, like 2024.'); return }
    if (!district) { fail('Please select the district.'); return }
    if (!office) { fail('Please select the Tahsildar office.'); return }
    if (!picture.sessionId) { fail('The picture did not load. Please press the refresh button next to it.'); return }
    if (!answer.trim()) { fail('Please type the characters in the picture.'); return }
    const body = { session_id: picture.sessionId, captcha: answer.trim(), district_id: district, office_id: office, doc_no: docNo, year }
    request.run(async (signal) => {
      try {
        return await regDocPdf(body, { signal })
      } finally {
        newPicture()  // the portal spends a picture on every try, right or wrong
      }
    })
  }

  return (
    <div className="page">
      <div className="page-heading">
        <div className="page-badge">
          <span style={{ width: 6, height: 6, borderRadius: '50%', background: '#1a6b4a', display: 'inline-block' }} />
          Revenue dept
        </div>
        <h1 className="page-title">Registered Document</h1>
        <p className="page-subtitle">
          A farm-land document registered on Bhu Bharati or Dharani since November 2020, found by its number, year and office.
        </p>
        <ul className="page-features">
          <li>Live from Bhu Bharati, the land records portal</li>
          <li>You type the picture’s characters, as on the portal</li>
          <li>The document’s details as the portal shows them</li>
        </ul>
      </div>

      <div className="card" style={{ padding: 24 }}>
        <form onSubmit={submit}>
          <div className="field">
            <label>Document Number <span className="req">*</span><span className="field-hint">As on the registered document</span></label>
            <input type="text" inputMode="numeric" placeholder="e.g. 1234" value={docNo} disabled={busy} autoComplete="off"
              onChange={(e) => { setDocNo(e.target.value.replace(/\D/g, '').slice(0, 7)); reset() }} />
          </div>
          <div className="field">
            <label>Year <span className="req">*</span></label>
            <input type="text" inputMode="numeric" placeholder={`e.g. ${THIS_YEAR - 1}`} value={year} disabled={busy} autoComplete="off"
              onChange={(e) => { setYear(e.target.value.replace(/\D/g, '').slice(0, 4)); reset() }} />
          </div>
          <div className="field">
            <label>District <span className="req">*</span></label>
            <SelectLoading loading={districts.loading} value={district} onChange={(e) => onDistrict(e.target.value)} disabled={busy}>
              <option value="">{districts.loading ? 'Loading districts…' : 'Select district'}</option>
              {districts.list.map((d) => <option key={d.value} value={d.value}>{d.label}</option>)}
            </SelectLoading>
          </div>
          <div className="field">
            <label>Tahsildar Office <span className="req">*</span><span className="field-hint">Where the document was registered</span></label>
            <SelectLoading loading={offices.loading} value={office} onChange={(e) => { setOffice(e.target.value); reset() }} disabled={!district || busy}>
              <option value="">{offices.loading ? 'Loading offices…' : district ? 'Select office' : 'Select district first'}</option>
              {offices.list.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
            </SelectLoading>
          </div>
          <div className="field">
            <label>Security Picture <span className="req">*</span><span className="field-hint">Type the characters you see</span></label>
            <div className="captcha-row">
              {picture.src
                ? <img src={picture.src} alt="Security picture: type the characters you see" />
                : <span className="captcha-placeholder">{picture.loading ? 'Loading the picture…' : 'No picture'}</span>}
              <button type="button" className="table-action-btn" onClick={newPicture} disabled={busy || picture.loading}
                aria-label="Show a new picture">
                <i className="ti ti-refresh" /> New picture
              </button>
            </div>
            {picture.error && <StatusMessage kind="error" message={picture.error} />}
            <input type="text" placeholder="Characters in the picture" value={answer} disabled={busy || !picture.sessionId}
              autoComplete="off" autoCapitalize="characters" maxLength={10}
              onChange={(e) => { setAnswer(e.target.value.replace(/[^A-Za-z0-9]/g, '')); reset() }} />
          </div>
          {error && <div className="field"><StatusMessage kind="error" message={error} /></div>}
          <button type="submit" className="submit-btn" disabled={busy}>
            <i className="ti ti-file-certificate" /> Get Document Details
          </button>
        </form>
        <div ref={setSlot} />
      </div>

      {result && <DocumentResult key={result.filename} first={result} slot={slot} />}

      <LoaderModal visible={busy} onCancel={cancel} title="Getting the document from Bhu Bharati…" />
    </div>
  )
}
