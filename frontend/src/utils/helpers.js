/** Harga ilustratif berdasarkan product_id (konsisten, tidak random) */
export function getFakePrice(productId) {
  const base = ((productId * 13 + 7) % 450 + 15) * 1000
  return base.toLocaleString('id-ID')
}

/** Rating bintang dari recommendation_score (3.5 – 5.0) */
export function getStarRating(score) {
  return Math.min(5, (3.5 + score * 1.5)).toFixed(1)
}

/** Warna background berdasarkan nama departemen produk */
export function getDeptColor(department = '') {
  const map = {
    produce:              'from-emerald-400 to-green-500',
    dairy:                'from-sky-400 to-blue-500',
    'dairy eggs':         'from-sky-400 to-blue-500',
    beverages:            'from-cyan-400 to-teal-500',
    meat:                 'from-red-400 to-rose-500',
    'meat seafood':       'from-red-400 to-rose-500',
    seafood:              'from-blue-400 to-indigo-500',
    bakery:               'from-amber-400 to-yellow-500',
    snacks:               'from-orange-400 to-primary-500',
    frozen:               'from-indigo-400 to-purple-500',
    pantry:               'from-lime-400 to-green-500',
    breakfast:            'from-yellow-400 to-orange-400',
    'personal care':      'from-pink-400 to-rose-400',
    household:            'from-gray-400 to-slate-500',
    babies:               'from-fuchsia-300 to-pink-400',
    'international foods':'from-violet-400 to-purple-500',
    'canned goods':       'from-stone-400 to-gray-500',
    deli:                 'from-amber-500 to-orange-500',
    'dry goods pasta':    'from-yellow-500 to-amber-500',
    'bulk foods':         'from-teal-400 to-cyan-500',
    alcohol:              'from-purple-500 to-violet-600',
  }
  const key = department.toLowerCase().trim()
  return map[key] || 'from-primary-400 to-orange-500'
}

/** Emoji produk berdasarkan departemen */
export function getDeptEmoji(department = '') {
  const map = {
    produce: '🥦', dairy: '🥛', 'dairy eggs': '🥚', beverages: '🥤',
    meat: '🥩', 'meat seafood': '🐟', seafood: '🦐', bakery: '🍞',
    snacks: '🍿', frozen: '🧊', pantry: '🫙', breakfast: '🥣',
    'personal care': '🧴', household: '🧹', babies: '👶',
    'international foods': '🌍', 'canned goods': '🥫',
    deli: '🥪', 'dry goods pasta': '🍝', 'bulk foods': '🛒',
    alcohol: '🍷',
  }
  return map[department.toLowerCase().trim()] || '🛍️'
}

/** Format angka besar */
export function formatNumber(n) {
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M'
  if (n >= 1_000)     return (n / 1_000).toFixed(1) + 'K'
  return n?.toLocaleString() ?? '0'
}

/** Ambil inisial dari nama produk */
export function getInitials(name = '') {
  return name.split(' ').slice(0, 2).map(w => w[0]).join('').toUpperCase()
}

/** Capitalize */
export function capitalize(str = '') {
  return str.charAt(0).toUpperCase() + str.slice(1)
}

/** Ripple effect */
export function createRipple(event) {
  const btn    = event.currentTarget
  const circle = document.createElement('span')
  const rect   = btn.getBoundingClientRect()
  const size   = Math.max(rect.width, rect.height)
  circle.style.cssText = `width:${size}px;height:${size}px;left:${event.clientX-rect.left-size/2}px;top:${event.clientY-rect.top-size/2}px;`
  circle.classList.add('ripple-effect')
  btn.querySelector('.ripple-effect')?.remove()
  btn.appendChild(circle)
}
