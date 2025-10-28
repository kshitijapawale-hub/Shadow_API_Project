"use client"

import { useState } from "react"
import Link from "next/link"
import { ShoppingCart, Menu, X } from "lucide-react"
import PlantCard from "@/components/plant-card"
import { plants } from "@/lib/plants-data"

export default function Home() {
  const [isMenuOpen, setIsMenuOpen] = useState(false)

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="sticky top-0 z-50 bg-white border-b border-border">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-primary rounded-full flex items-center justify-center">
                <span className="text-primary-foreground font-bold text-lg">🌿</span>
              </div>
              <h1 className="text-2xl font-bold text-primary">GreenLeaf</h1>
            </div>

            {/* Desktop Navigation */}
            <nav className="hidden md:flex gap-8">
              <Link href="/" className="text-foreground hover:text-primary transition">
                Home
              </Link>
              <Link href="/dashboard" className="text-foreground hover:text-primary transition">
                Dashboard
              </Link>
              <Link href="#contact" className="text-foreground hover:text-primary transition">
                Contact
              </Link>
            </nav>

            {/* Mobile Menu Button */}
            <button className="md:hidden" onClick={() => setIsMenuOpen(!isMenuOpen)}>
              {isMenuOpen ? <X size={24} /> : <Menu size={24} />}
            </button>

            {/* Cart Icon */}
            <div className="hidden md:flex items-center gap-4">
              <button className="relative p-2 hover:bg-muted rounded-lg transition">
                <ShoppingCart size={20} />
                <span className="absolute top-1 right-1 w-4 h-4 bg-accent text-accent-foreground text-xs rounded-full flex items-center justify-center">
                  0
                </span>
              </button>
            </div>
          </div>

          {/* Mobile Navigation */}
          {isMenuOpen && (
            <nav className="md:hidden pb-4 flex flex-col gap-4">
              <Link href="/" className="text-foreground hover:text-primary transition">
                Home
              </Link>
              <Link href="/dashboard" className="text-foreground hover:text-primary transition">
                Dashboard
              </Link>
              <Link href="#contact" className="text-foreground hover:text-primary transition">
                Contact
              </Link>
            </nav>
          )}
        </div>
      </header>

      {/* Hero Section */}
      <section className="bg-gradient-to-br from-secondary/30 to-background py-12 md:py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <h2 className="text-4xl md:text-5xl font-bold text-foreground mb-4 text-balance">
              Fresh Plants Delivered to You
            </h2>
            <p className="text-lg text-muted-foreground mb-8 text-balance">
              Discover beautiful indoor plants that purify your air and brighten your space
            </p>
            <button className="bg-primary text-primary-foreground px-8 py-3 rounded-lg font-semibold hover:bg-accent transition">
              Shop Now
            </button>
          </div>
        </div>
      </section>

      {/* Plants Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <h3 className="text-3xl font-bold text-foreground mb-12 text-center">Our Collection</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {plants.map((plant) => (
            <PlantCard key={plant.id} plant={plant} />
          ))}
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-primary text-primary-foreground mt-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-8">
            <div>
              <h4 className="font-bold mb-4">About GreenLeaf</h4>
              <p className="text-sm opacity-90">We deliver fresh, healthy plants to bring nature into your home.</p>
            </div>
            <div>
              <h4 className="font-bold mb-4">Quick Links</h4>
              <ul className="text-sm space-y-2 opacity-90">
                <li>
                  <Link href="/" className="hover:opacity-100 transition">
                    Home
                  </Link>
                </li>
                <li>
                  <Link href="/dashboard" className="hover:opacity-100 transition">
                    Dashboard
                  </Link>
                </li>
                <li>
                  <Link href="#" className="hover:opacity-100 transition">
                    Contact
                  </Link>
                </li>
              </ul>
            </div>
            <div>
              <h4 className="font-bold mb-4">Contact</h4>
              <p className="text-sm opacity-90">Email: hello@greenleaf.com</p>
              <p className="text-sm opacity-90">Phone: +1 (555) 123-4567</p>
            </div>
          </div>
          <div className="border-t border-primary-foreground/20 pt-8 text-center text-sm opacity-90">
            <p>&copy; 2025 GreenLeaf Store. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}
