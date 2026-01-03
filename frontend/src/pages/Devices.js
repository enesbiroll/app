import React, { useState, useEffect } from 'react';
import { getDevices, createDevice } from '../services/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { toast } from 'sonner';

const Devices = () => {
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  
  const [formData, setFormData] = useState({
    mac_address: '',
    device_name: '',
    device_type: 'smartphone',
    owner_name: '',
    owner_email: '',
    authorization_type: 'permanent',
    notes: ''
  });

  useEffect(() => {
    fetchDevices();
  }, []);

  const fetchDevices = async () => {
    try {
      const data = await getDevices();
      setDevices(data);
    } catch (error) {
      toast.error('Failed to load devices');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      await createDevice(formData);
      toast.success('Device authorized successfully');
      setDialogOpen(false);
      resetForm();
      fetchDevices();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Operation failed');
    }
  };

  const resetForm = () => {
    setFormData({
      mac_address: '',
      device_name: '',
      device_type: 'smartphone',
      owner_name: '',
      owner_email: '',
      authorization_type: 'permanent',
      notes: ''
    });
  };

  const filteredDevices = devices.filter(device =>
    device.mac_address.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (device.device_name && device.device_name.toLowerCase().includes(searchTerm.toLowerCase())) ||
    (device.owner_name && device.owner_name.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  const getStatusBadge = (status) => {
    const styles = {
      authorized: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
      blocked: 'bg-red-500/20 text-red-400 border-red-500/30',
      pending: 'bg-amber-500/20 text-amber-400 border-amber-500/30'
    };
    return (
      <span className={`px-2 py-1 rounded-full text-xs font-medium border ${styles[status] || styles.pending}`}>
        {status}
      </span>
    );
  };

  if (loading) {
    return <div className="flex items-center justify-center h-64"><div className="text-slate-400">Loading...</div></div>;
  }

  return (
    <div className="space-y-6" data-testid="devices-page">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-white mb-2">Authorized Devices</h2>
          <p className="text-slate-400">Manage MAC address authorization</p>
        </div>
        
        <Dialog open={dialogOpen} onOpenChange={(open) => { setDialogOpen(open); if (!open) resetForm(); }}>
          <DialogTrigger asChild>
            <Button className="bg-gradient-to-r from-purple-500 to-violet-500 hover:from-purple-600 hover:to-violet-600" data-testid="create-device-button">
              <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
              </svg>
              Authorize Device
            </Button>
          </DialogTrigger>
          
          <DialogContent className="bg-slate-800 border-slate-700 text-white max-w-2xl">
            <DialogHeader>
              <DialogTitle className="text-white">Authorize New Device</DialogTitle>
            </DialogHeader>
            
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="mac_address" className="text-slate-200">MAC Address *</Label>
                <Input
                  id="mac_address"
                  placeholder="AA:BB:CC:DD:EE:FF"
                  value={formData.mac_address}
                  onChange={(e) => setFormData({...formData, mac_address: e.target.value.toUpperCase()})}
                  required
                  pattern="^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$"
                  data-testid="device-mac-input"
                  className="bg-slate-700/50 border-slate-600 text-white font-mono"
                />
              </div>
              
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="device_name" className="text-slate-200">Device Name</Label>
                  <Input
                    id="device_name"
                    value={formData.device_name}
                    onChange={(e) => setFormData({...formData, device_name: e.target.value})}
                    className="bg-slate-700/50 border-slate-600 text-white"
                  />
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="device_type" className="text-slate-200">Device Type</Label>
                  <Select value={formData.device_type} onValueChange={(value) => setFormData({...formData, device_type: value})}>
                    <SelectTrigger className="bg-slate-700/50 border-slate-600 text-white">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent className="bg-slate-800 border-slate-700">
                      <SelectItem value="smartphone">Smartphone</SelectItem>
                      <SelectItem value="laptop">Laptop</SelectItem>
                      <SelectItem value="tablet">Tablet</SelectItem>
                      <SelectItem value="iot">IoT Device</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
              
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="owner_name" className="text-slate-200">Owner Name</Label>
                  <Input
                    id="owner_name"
                    value={formData.owner_name}
                    onChange={(e) => setFormData({...formData, owner_name: e.target.value})}
                    className="bg-slate-700/50 border-slate-600 text-white"
                  />
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="owner_email" className="text-slate-200">Owner Email</Label>
                  <Input
                    id="owner_email"
                    type="email"
                    value={formData.owner_email}
                    onChange={(e) => setFormData({...formData, owner_email: e.target.value})}
                    className="bg-slate-700/50 border-slate-600 text-white"
                  />
                </div>
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="notes" className="text-slate-200">Notes</Label>
                <Input
                  id="notes"
                  value={formData.notes}
                  onChange={(e) => setFormData({...formData, notes: e.target.value})}
                  className="bg-slate-700/50 border-slate-600 text-white"
                />
              </div>
              
              <div className="flex justify-end space-x-3 pt-4">
                <Button type="button" variant="outline" onClick={() => { setDialogOpen(false); resetForm(); }} className="border-slate-600 text-slate-300 hover:bg-slate-700">
                  Cancel
                </Button>
                <Button type="submit" className="bg-gradient-to-r from-purple-500 to-violet-500 hover:from-purple-600 hover:to-violet-600" data-testid="device-submit-button">
                  Authorize Device
                </Button>
              </div>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      <Card className="bg-slate-800/50 border-slate-700 backdrop-blur">
        <CardHeader>
          <CardTitle className="text-white flex items-center justify-between">
            <span>All Devices ({filteredDevices.length})</span>
            <Input placeholder="Search devices..." value={searchTerm} onChange={(e) => setSearchTerm(e.target.value)} className="max-w-xs bg-slate-700/50 border-slate-600 text-white" />
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">MAC Address</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">Device Name</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">Type</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">Owner</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {filteredDevices.map((device) => (
                  <tr key={device.id} className="border-b border-slate-700/50 hover:bg-slate-700/30" data-testid={`device-row-${device.id}`}>
                    <td className="py-3 px-4 text-white font-mono text-sm">{device.mac_address}</td>
                    <td className="py-3 px-4 text-slate-300">{device.device_name || '-'}</td>
                    <td className="py-3 px-4 text-slate-300">{device.device_type || '-'}</td>
                    <td className="py-3 px-4 text-slate-300">{device.owner_name || '-'}</td>
                    <td className="py-3 px-4">{getStatusBadge(device.status)}</td>
                  </tr>
                ))}
                
                {filteredDevices.length === 0 && (
                  <tr>
                    <td colSpan="5" className="py-12 text-center text-slate-400">No devices found</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Devices;