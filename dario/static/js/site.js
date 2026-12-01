// Behaviours ported from the original site (see research/REA.md, "Interactive elements").
// No dependencies, no analytics.
(function () {
  var root = document.documentElement

  // 1. dark-mode toggle (same localStorage key as the original: "darkMode")
  var toggle = document.querySelector('.switch .checkbox')
  if (toggle) {
    toggle.checked = root.getAttribute('data-color-mode') === 'dark'
    toggle.addEventListener('change', function () {
      var dark = toggle.checked
      root.setAttribute('data-color-mode', dark ? 'dark' : 'light')
      try { localStorage.setItem('darkMode', String(dark)) } catch (e) {}
    })
  }

  // 2. home intro "更多" expander (mobile only via CSS)
  var more = document.querySelector('.intro .more')
  if (more) {
    more.addEventListener('click', function (e) {
      e.preventDefault()
      more.closest('.intro').setAttribute('data-expanded', '')
    })
  }

  // 3. contents (TOC): fixed column on desktop, overlay <=991px
  var btn = document.querySelector('.contentsButton')
  var nav = document.getElementById('contents')
  var mq = window.matchMedia('(max-width: 991px)')
  function setOpen(open) {
    if (!btn || !nav) return
    btn.setAttribute('data-open', String(open))
    btn.setAttribute('aria-expanded', String(open))
    nav.setAttribute('data-open', String(open))
  }
  if (btn && nav) {
    setOpen(!mq.matches)
    btn.addEventListener('click', function () { setOpen(nav.getAttribute('data-open') !== 'true') })
    nav.addEventListener('click', function (e) { if (e.target.closest('a') && mq.matches) setOpen(false) })
    mq.addEventListener('change', function () { setOpen(!mq.matches) })
    // highlight the current section
    var links = nav.querySelectorAll('.contentsLink')
    var heads = Array.prototype.map.call(links, function (a) { return document.getElementById(decodeURIComponent(a.hash.slice(1))) })
    function current() {
      var idx = -1
      heads.forEach(function (h, i) { if (h && h.getBoundingClientRect().top < 160) idx = i })
      links.forEach(function (a, i) { if (i === idx) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current') })
    }
    window.addEventListener('scroll', current, { passive: true }); current()
  }

  // 4. sticky header hides on scroll-down (<=991px)
  var header = document.querySelector('.site-header')
  var lastY = window.scrollY
  window.addEventListener('scroll', function () {
    if (!header) return
    var y = window.scrollY
    if (mq.matches && y > lastY && y > 80 && !(nav && nav.getAttribute('data-open') === 'true')) header.setAttribute('data-hidden', '')
    else header.removeAttribute('data-hidden')
    lastY = y
  }, { passive: true })

  // 5. footnote tooltips: clicking a ref dismisses its tooltip until the pointer leaves
  document.querySelectorAll('.ref').forEach(function (ref) {
    ref.addEventListener('click', function () { ref.setAttribute('data-dismissed', '') })
    ref.addEventListener('mouseleave', function () { ref.removeAttribute('data-dismissed') })
    ref.addEventListener('blur', function () { ref.removeAttribute('data-dismissed') })
  })
})()
