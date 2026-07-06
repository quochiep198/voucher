export interface Product {
  id: string;
  name: string;
  price: number;
  originalPrice?: number;
  image: string;
  category: string;
  rating: number;
  reviewsCount: number;
  specs: {
    cpu?: string;
    ram?: string;
    vga?: string;
    ssd?: string;
    screen?: string;
    brand?: string;
    [key: string]: string | undefined;
  };
  brand: string;
  description?: string;
  inSlider?: boolean;
}

export interface SidebarItem {
  id: string;
  label: string;
  value: string;
  iconName: string;
  order: number;
}
