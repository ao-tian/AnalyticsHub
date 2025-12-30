import { createContext, useContext, useState } from 'react'

const FilterContext = createContext()

export function FilterProvider({ children }) {
  const [filters, setFilters] = useState({})
  const [generatedSQL, setGeneratedSQL] = useState('')

  const updateFilters = (newFilters) => {
    // Only update if filters actually changed (by value, not reference)
    setFilters((prevFilters) => {
      const prevStr = JSON.stringify(prevFilters)
      const newStr = JSON.stringify(newFilters)
      if (prevStr !== newStr) {
        return newFilters
      }
      return prevFilters // Return same reference if unchanged
    })
  }

  const clearFilters = () => {
    setFilters({})
    setGeneratedSQL('')
  }

  return (
    <FilterContext.Provider
      value={{
        filters,
        generatedSQL,
        updateFilters,
        setGeneratedSQL,
        clearFilters,
      }}
    >
      {children}
    </FilterContext.Provider>
  )
}

export function useFilters() {
  const context = useContext(FilterContext)
  if (!context) {
    throw new Error('useFilters must be used within FilterProvider')
  }
  return context
}

