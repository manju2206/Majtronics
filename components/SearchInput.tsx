// *********************
// Role of the component: Search input element with auto-suggestions located in the header
// Name of the component: SearchInput.tsx
// Developer: Enhanced with auto-suggestions
// Version: 2.0
// Component call: <SearchInput />
// Input parameters: no input parameters
// Output: form with search input, suggestions dropdown, and button
// *********************

"use client";
import { useRouter } from "next/navigation";
import React, { useState, useEffect, useRef } from "react";

interface Product {
  id: string;
  title: string;
  price: number;
  mainImage: string;
}

const SearchInput = () => {
  const [searchInput, setSearchInput] = useState<string>("");
  const [suggestions, setSuggestions] = useState<Product[]>([]);
  const [showSuggestions, setShowSuggestions] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [selectedIndex, setSelectedIndex] = useState<number>(-1);
  const router = useRouter();
  const inputRef = useRef<HTMLInputElement>(null);
  const suggestionsRef = useRef<HTMLDivElement>(null);

  // Debounced search function
  const debounce = (func: Function, delay: number) => {
    let timeoutId: NodeJS.Timeout;
    return (...args: any[]) => {
      clearTimeout(timeoutId);
      timeoutId = setTimeout(() => func(...args), delay);
    };
  };

  // Fetch suggestions from API
  const fetchSuggestions = async (query: string) => {
    if (!query.trim()) {
      setSuggestions([]);
      setShowSuggestions(false);
      return;
    }

    setIsLoading(true);
    try {
      const response = await fetch(
        `http://localhost:3001/api/search?query=${encodeURIComponent(query)}&limit=5`
      );
      const data = await response.json();
      console.log("Fetched suggestions:", data); // Added log to inspect data structure
      setSuggestions(data.slice(0, 5));
      setShowSuggestions(true);
    } catch (error) {
      console.error("Error fetching suggestions:", error);
      setSuggestions([]);
    } finally {
      setIsLoading(false);
    }
  };

  // Debounced version of fetchSuggestions
  const debouncedFetchSuggestions = debounce(fetchSuggestions, 300);

  // Handle input change
  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setSearchInput(value);
    setSelectedIndex(-1);
    
    if (value.trim()) {
      debouncedFetchSuggestions(value);
    } else {
      setSuggestions([]);
      setShowSuggestions(false);
    }
  };

  // Handle form submission
  const searchProducts = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const query = searchInput.trim() || "";
    if (query) {
      router.push(`/search?search=${encodeURIComponent(query)}`);
      setSearchInput("");
      setShowSuggestions(false);
    }
  };

  // Handle suggestion click
  const handleSuggestionClick = (product: Product) => {
    const query = product.title || "";
    setSearchInput(query);
    setShowSuggestions(false);
    router.push(`/search?search=${encodeURIComponent(query)}`);
    setSearchInput("");
  };

  // Handle keyboard navigation
  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (!showSuggestions || suggestions.length === 0) return;

    switch (e.key) {
      case "ArrowDown":
        e.preventDefault();
        setSelectedIndex((prev) => (prev + 1) % suggestions.length);
        break;
      case "ArrowUp":
        e.preventDefault();
        setSelectedIndex((prev) => (prev - 1 + suggestions.length) % suggestions.length);
        break;
      case "Enter":
        e.preventDefault();
        if (selectedIndex >= 0 && selectedIndex < suggestions.length) {
          handleSuggestionClick(suggestions[selectedIndex]);
        } else {
          searchProducts(e as any);
        }
        break;
      case "Escape":
        setShowSuggestions(false);
        break;
    }
  };

  // Handle click outside to close suggestions
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        suggestionsRef.current &&
        !suggestionsRef.current.contains(event.target as Node) &&
        inputRef.current &&
        !inputRef.current.contains(event.target as Node)
      ) {
        setShowSuggestions(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, []);

  // Highlight matching text
  const highlightMatch = (text: string = "", query: string) => {
    if (!query) return text;
    const regex = new RegExp(`(${query})`, "gi");
    return text.replace(regex, "<mark>$1</mark>");
  };

  return (
    <div className="relative w-full">
      <form className="flex w-full justify-center" onSubmit={searchProducts}>
        <input
          ref={inputRef}
          type="text"
          value={searchInput}
          onChange={handleInputChange}
          onKeyDown={handleKeyDown}
          placeholder="Search products..."
          className="bg-gray-50 input input-bordered w-[70%] rounded-r-none outline-none focus:outline-none max-sm:w-full"
        />
        <button 
          type="submit" 
          className="btn bg-blue-500 text-white rounded-l-none rounded-r-xl hover:bg-blue-600"
          disabled={isLoading}
        >
          {isLoading ? (
            <span className="loading loading-spinner loading-sm"></span>
          ) : (
            "Search"
          )}
        </button>
      </form>

      {/* Suggestions Dropdown */}
      {showSuggestions && suggestions.length > 0 && (
        <div 
          ref={suggestionsRef}
          className="absolute z-50 w-full mt-1 bg-white border border-gray-300 rounded-lg shadow-lg max-h-80 overflow-y-auto"
        >
          {suggestions.map((product, index) => (
            <div
              key={product.id}
              className={`flex items-center p-3 cursor-pointer hover:bg-gray-100 ${
                index === selectedIndex ? "bg-gray-100" : ""
              }`}
              onClick={() => handleSuggestionClick(product)}
            >
              <img
                src={product.mainImage || "/product_placeholder.jpg"}
                alt={product.title || "Product image"}
                className="w-12 h-12 object-cover rounded mr-3"
                onError={(e) => {
                  (e.target as HTMLImageElement).src = "/product_placeholder.jpg";
                }}
              />
              <div>
                <p 
                  className="text-sm font-medium text-gray-900"
                  dangerouslySetInnerHTML={{
                    __html: product.title ? highlightMatch(product.title, searchInput) : "Unnamed product"
                  }}
                />
                <p className="text-xs text-gray-500">${product.price ?? "N/A"}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* No results message */}
      {showSuggestions && suggestions.length === 0 && searchInput && !isLoading && (
        <div className="absolute z-50 w-full mt-1 bg-white border border-gray-300 rounded-lg shadow-lg p-3">
          <p className="text-sm text-gray-500">No products found</p>
        </div>
      )}
    </div>
  );
};

export default SearchInput;
