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
const email = document.querySelector('#email')
if (email) {
email.oninput = () => email.setCustomValidity(/@(gmail|hotmail|yahoo|outlook|icloud|protonmail|live)\./i.test(email.value) ? 'Enter your business email address.' : '')
document.querySelector('form').onsubmit = e => {
  e.preventDefault()
  const body = Array.from(new FormData(e.target), ([k,v]) => k + ': ' + v).join('\n')
  location.href = 'mailto:contact@airasilicon.in?subject=' + encodeURIComponent(scope.value) + '&body=' + encodeURIComponent(body)
  e.target.querySelector('p').textContent = 'If your email app didn’t open, send your inquiry to contact@airasilicon.in.'
}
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
