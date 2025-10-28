// Mobile menu toggle
const menuToggle = document.getElementById("menuToggle")
const navMobile = document.getElementById("navMobile")

if (menuToggle) {
  menuToggle.addEventListener("click", () => {
    navMobile.classList.toggle("active")
  })
}

// Close mobile menu when a link is clicked
const mobileLinks = document.querySelectorAll(".nav-mobile .nav-link")
mobileLinks.forEach((link) => {
  link.addEventListener("click", () => {
    navMobile.classList.remove("active")
  })
})
