// Keep direct file previews usable without changing hosted links.
if (location.protocol === 'file:') {
  for (const link of document.querySelectorAll('a[href^="/"]')) {
    if (/^\/[a-z-]*$/.test(link.pathname)) {
      link.href = (link.pathname.slice(1) || 'index') + '.html' + link.search + link.hash
    }
  }
}

const menu = document.querySelector('#menu')
function toggle(open) {
  if (!open) closeGroup()
  menu.setAttribute('aria-expanded', open)
  menu.textContent = open ? '×' : '☰'
  document.querySelector('#links').classList.toggle('open', open)
}
menu.onclick = () => toggle(menu.getAttribute('aria-expanded') !== 'true')
const navigation = document.querySelector('#links')
const mobile = matchMedia('(max-width: 1050px)')
function closeGroup(restoreFocus = false) {
  const group = navigation.querySelector('details[open]')
  if (!group) return
  group.open = false
  if (restoreFocus) group.querySelector('summary').focus()
}
menu.addEventListener('click', () => {
  if (navigation.classList.contains('open')) navigation.querySelector('summary').focus()
})
navigation.addEventListener('click', event => {
  const summary = event.target.closest('summary')
  if (summary && !summary.parentElement.open) closeGroup()
  if (event.target.closest('a')) toggle(false)
})
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return
  if (navigation.querySelector('details[open]')) closeGroup(true)
  else if (navigation.classList.contains('open')) {
    toggle(false)
    menu.focus()
  }
})
for (const type of ['click', 'focusin']) {
  document.addEventListener(type, event => {
    if (!navigation.contains(event.target) && !menu.contains(event.target)) toggle(false)
    else if (type === 'focusin' && event.target.closest('summary') && !event.target.closest('details').open) closeGroup()
  })
}
mobile.addEventListener('change', () => toggle(false))
const scope = document.querySelector('#scope')
if (scope) {
  const selected = new URLSearchParams(location.search).get("scope")
  scope.selectedIndex = /^[0-3]$/.test(selected) ? Number(selected) : 4
  if (selected === 'firmware') scope.value = 'Embedded Firmware Development'
  // The separate inquiry service accepts only the original five categories.
  const project = scope.form.elements.namedItem('Project')
  const limit = project.maxLength
  const updateLimit = () => {
    project.maxLength = scope.selectedOptions[0].dataset.apiArea ? limit - scope.value.length - 1 : limit
    project.setCustomValidity(project.value.length > project.maxLength
      ? 'Shorten your project details to ' + project.maxLength + ' characters.' : '')
  }
  scope.addEventListener('change', updateLimit)
  project.addEventListener('input', updateLimit)
  updateLimit()
}
document.addEventListener('click', e => {
  const link = e.target.closest('a[href^="#"]')
  if (!link) return
  toggle(false)
  const target = document.querySelector(link.hash)
  if (target instanceof HTMLDetailsElement) target.open = true
})
function reveal() {
  const el = document.getElementById(location.hash.slice(1))
  if (el instanceof HTMLDetailsElement) el.open = true
}
window.onhashchange = reveal
reveal()
const inquiry = document.querySelector('form#project')
if (inquiry && scope) {
  const status = inquiry.querySelector('[role="status"]')
  const manual = inquiry.querySelector('#manual-copy')
  const copy = inquiry.querySelector('#copy-inquiry')
  const recipient = 'contact@airasilicon.in'
  const body = () => Array.from(new FormData(inquiry)).filter(([,value]) => value.trim()).map(([key, value]) => key + ': ' + value.trim()).join('\n')
  inquiry.addEventListener('input', () => {
    manual.hidden = true
    manual.querySelector('textarea').value = ''
    status.textContent = 'Review your inquiry before sending it.'
  })
  const send = inquiry.querySelector('button[type="submit"]')
  const draft = inquiry.querySelector('#draft-inquiry')
  const value = key => inquiry.elements.namedItem(key).value.trim()
  let sending = false
  inquiry.addEventListener('input', () => { if (!sending) send.disabled = false })
  inquiry.onsubmit = async event => {
    event.preventDefault()
    if (sending || send.disabled) return
    const payload = {name:value('Full Name'), email:value('Email'), company:value('Company / Entity'),
      area:scope.value, project:value('Project')}
    const apiArea = scope.selectedOptions[0].dataset.apiArea
    if (apiArea) {
      payload.project = [scope.value, payload.project].filter(Boolean).join('\n')
      payload.area = apiArea
    }
    if (!payload.name) return
    sending = true
    const fields = [...inquiry.elements]
    fields.forEach(field => field.disabled = true)
    status.textContent = 'Sending your inquiry…'
    const controller = new AbortController()
    const timer = setTimeout(() => controller.abort(), 25000)
    let accepted = false
    try {
      const response = await fetch('https://hiring.airasilicon.in/api/inquiry', {
        method:'POST', headers:{'Content-Type':'application/json'}, credentials:'omit',
        body:JSON.stringify(payload), signal:controller.signal
      })
      if (response.status === 429) {
        status.textContent = 'Direct sending is temporarily limited. Use Create email draft or try again later.'
      } else if (response.status === 400) {
        status.textContent = 'Check your name and email address, or use Create email draft.'
      } else {
        if (!response.ok) throw Error()
        const result = await response.json()
        if (!result.accepted || !result.reference) throw Error()
        accepted = true
        status.textContent = 'Our email service accepted your inquiry for delivery. Reference ' + result.reference + '.'
      }
    } catch {
      status.textContent = 'We couldn’t confirm delivery. Your details are still here. You can use Create email draft or Copy inquiry.'
    } finally {
      clearTimeout(timer)
      fields.forEach(field => field.disabled = false)
      send.disabled = accepted
      sending = false
    }
  }
  draft.onclick = () => {
    if (!inquiry.reportValidity()) return
    const url = 'mailto:' + recipient + '?subject=' + encodeURIComponent(scope.value) + '&body=' + encodeURIComponent(body())
    if (url.length > 1900) {
      status.textContent = 'This draft may be too long for an email link. Use Copy inquiry and send it to ' + recipient + '.'
      return
    }
    status.textContent = 'Send the draft in your email app. If it didn’t open, use Copy inquiry and email ' + recipient + '.'
    location.href = url
  }
  copy.onclick = async () => {
    if (!inquiry.reportValidity()) return
    const message = body()
    try {
      await navigator.clipboard.writeText(message)
      status.textContent = 'Inquiry copied. Paste it into an email to ' + recipient + ' and send it.'
    } catch {
      manual.hidden = false
      const text = manual.querySelector('textarea')
      text.value = message
      text.focus()
      text.select()
      status.textContent = 'Copy the selected text and send it to ' + recipient + '.'
    }
  }
  send.disabled = draft.disabled = copy.disabled = false
}

// Preserve bookmarks from the original single-page site.
if (document.querySelector('.hero')) {
  const legacy = ['contact','careers','solutions','about','fpga','rtl','teams','lab']
  const redirect = () => {
    const name = location.hash.slice(1)
    if (legacy.includes(name)) location.replace(location.protocol === 'file:' ? name + '.html' : '/' + name)
  }
  window.addEventListener('hashchange', redirect)
  redirect()
}

// Track real loading without holding up navigation or the first paint.
const root = document.documentElement
if (document.readyState !== 'complete') {
  root.classList.add('loading')
  window.addEventListener('load', () => root.classList.remove('loading'), {once:true})
}
const chip = document.querySelector('.chip')
if (chip) {
  const illuminate = () => {
    if (chip.naturalWidth) chip.parentElement.classList.add('illuminated')
  }
  if (chip.complete) illuminate()
  else chip.addEventListener('load', illuminate, {once:true})
}
